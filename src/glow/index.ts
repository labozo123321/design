import { registerRoot } from "remotion";
import { GlowRoot } from "./Root";

/** Glow's own entry point: only its compositions (and only the local font), so a render needs no network. */
registerRoot(GlowRoot);
