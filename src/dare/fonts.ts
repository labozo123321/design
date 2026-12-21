import { continueRender, delayRender, staticFile } from "remotion";
import { fontReady as nunitoReady, onFontReady as onNunito } from "../lift/fonts";

/** Caveat (SIL Open Font License) for the handwriting on the sticky notes, plus Nunito for captions. */
export const HAND_FONT = "CaveatDare";
export { LIFT_FONT as UI_FONT } from "../lift/fonts";

let ready = false;
const waiters: (() => void)[] = [];
export const fontsReady = () => ready && nunitoReady();
export const onFontsReady = (f: () => void) => {
  const go = () => onNunito(f);
  if (ready) go();
  else waiters.push(go);
};

if (typeof document !== "undefined") {
  const handle = delayRender("Loading Caveat");
  const face = new FontFace(HAND_FONT, `url(${staticFile("dare/fonts/caveat-latin-700-normal.woff2")}) format("woff2")`, { weight: "700" });
  const done = () => {
    ready = true;
    waiters.splice(0).forEach((w) => w());
    continueRender(handle);
  };
  face
    .load()
    .then((f) => {
      document.fonts.add(f);
      return document.fonts.load(`700 40px ${HAND_FONT}`);
    })
    .then(done)
    .catch((e) => {
      console.error("font", e);
      done();
    });
}
