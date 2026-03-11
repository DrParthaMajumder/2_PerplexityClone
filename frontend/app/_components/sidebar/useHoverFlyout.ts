/**
 * useHoverFlyout - Custom hook to show/hide a flyout on hover.
 *
 * open       : boolean, whether the flyout is visible
 * onEnter    : call on mouse enter, opens flyout immediately
 * onLeave    : call on mouse leave, closes flyout after `closeDelay` ms
 * closeDelay : optional delay before closing (default 120ms)
 */
"use client";

import { useRef, useState } from "react";

export function useHoverFlyout(closeDelay = 120) {
  const [open, setOpen] = useState(false);
  const closeRef = useRef<number | null>(null);

  const onEnter = () => {
    if (closeRef.current) window.clearTimeout(closeRef.current);
    setOpen(true);
  };

  const onLeave = () => {
    closeRef.current = window.setTimeout(() => setOpen(false), closeDelay);
  };

  return { open, onEnter, onLeave } as const;
}
