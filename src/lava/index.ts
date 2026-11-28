import { registerRoot } from "remotion";
import { LavaRoot } from "./Root";

/** Lava's own entry point: only its compositions (and only the local font), so a render needs no network. */
registerRoot(LavaRoot);
