import { registerRoot } from "remotion";
import { DareRoot } from "./Root";

/** Dare's own entry point: only its compositions and local fonts, so a render needs no network. */
registerRoot(DareRoot);
