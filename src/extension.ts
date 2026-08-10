import {
  initialize,
  Track,
  type ActivationContext,
  type ContextMenuScope,
  type ExtensionContext,
  type Handle,
  type Song,
} from "@ableton-extensions/sdk";

type Context = ExtensionContext<"1.0.0">;

const COMMAND_ID = "audiosina-empty-duplicate-track.emptyDuplicate";
const MENU_LABEL = "Duplicate Track Without Clips";

// Track headers only. The action is about the track as a whole, so hanging it
// off clips or slots would just crowd menus that are already long.
const SCOPES: ContextMenuScope<"1.0.0">[] = ["AudioTrack", "MidiTrack"];

export function activate(activation: ActivationContext) {
  const context = initialize(activation, "1.0.0");

  context.commands.registerCommand(COMMAND_ID, (...args) => {
    const track = context.getObjectFromHandle(args[0] as Handle, Track);
    if (!track) {
      console.error("Could not resolve the clicked track.");
      return;
    }

    emptyDuplicate(context, track)
      .then(() => console.log(`Duplicated "${track.name}" without its clips.`))
      .catch((error) => console.error("Empty duplicate failed:", error));
  });

  for (const scope of SCOPES) {
    context.ui
      .registerContextMenuAction(scope, MENU_LABEL, COMMAND_ID)
      .catch((error) =>
        console.error(`Failed to register action for ${scope}:`, error),
      );
  }
}

/**
 * Duplicates a track, then strips every clip from the copy. Devices, mixer
 * settings, routing and naming come along untouched, because Live's own
 * duplicate carries those and we only remove clips afterwards.
 */
async function emptyDuplicate(context: Context, track: Track<"1.0.0">) {
  const { song } = context.application;

  const duplicate = await context.withinTransaction(() =>
    song.duplicateTrack(track),
  );

  // Duplicating a group track brings its children along, clips and all.
  const targets = [duplicate, ...descendantsOf(song, duplicate)];

  await context.withinTransaction(() =>
    Promise.all(targets.flatMap((target) => clearClips(target))),
  );

  return duplicate;
}

/** Deletes every clip on a track: session slots, arrangement and take lanes. */
function clearClips(track: Track<"1.0.0">): Promise<void>[] {
  const deletions: Promise<void>[] = [];

  for (const slot of track.clipSlots) {
    if (slot.clip) {
      deletions.push(slot.deleteClip());
    }
  }

  // A clip can surface in both `arrangementClips` and a take lane, so dedupe
  // by instance, which works because the SDK caches one object per handle,
  // to avoid a double delete of the same clip.
  const arrangementClips = new Set(track.arrangementClips);
  for (const lane of track.takeLanes) {
    for (const clip of lane.clips) {
      arrangementClips.add(clip);
    }
  }
  for (const clip of arrangementClips) {
    deletions.push(track.deleteClip(clip));
  }

  return deletions;
}

/** Every track nested inside `parent`, at any depth. */
function descendantsOf(song: Song<"1.0.0">, parent: Track<"1.0.0">) {
  return song.tracks.filter((candidate) => {
    for (let group = candidate.groupTrack; group; group = group.groupTrack) {
      if (group === parent) {
        return true;
      }
    }
    return false;
  });
}
