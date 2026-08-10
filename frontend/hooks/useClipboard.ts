"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const COPIED_FEEDBACK_MS = 2000;

/** Copy-to-clipboard with transient "Copied!" feedback, shared by every copy button. */
export function useClipboard() {
  const [copied, setCopied] = useState(false);
  const [failed, setFailed] = useState(false);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);

  // Without this, resetting state on an unmounted component warns in dev and
  // leaks the timer when a user copies then navigates away.
  useEffect(() => () => clearTimeout(timeoutRef.current), []);

  const copy = useCallback(async (text: string) => {
    clearTimeout(timeoutRef.current);
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setFailed(false);
    } catch {
      setCopied(false);
      setFailed(true);
    }
    timeoutRef.current = setTimeout(() => {
      setCopied(false);
      setFailed(false);
    }, COPIED_FEEDBACK_MS);
  }, []);

  return { copied, failed, copy };
}
