/**
 * Sizes the bar's window to what is drawn, at most once a frame and only when the size changed.
 * Every resize of a native glass window redraws it, so a needless one shows as a flicker.
 */
export type Place = (width: number, height: number) => void;
export type Schedule = (run: () => void) => void;

export function createBarSizer(place: Place, schedule: Schedule): (width: number, height: number) => void {
  let pending: [number, number] | null = null;
  let last = "";
  return (width, height) => {
    const waiting = pending !== null;
    pending = [Math.ceil(width), Math.ceil(height)];
    if (waiting) return;
    schedule(() => {
      const [w, h] = pending ?? [0, 0];
      pending = null;
      const size = `${w}x${h}`;
      if (w === 0 || h === 0 || size === last) return;
      last = size;
      place(w, h);
    });
  };
}
