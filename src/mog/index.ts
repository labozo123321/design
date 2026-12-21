import { registerRoot } from "remotion";
import { MogRoot } from "./Root";

/** Mog's own entry point: only its compositions and local fonts, so a render needs no network. */
registerRoot(MogRoot);
