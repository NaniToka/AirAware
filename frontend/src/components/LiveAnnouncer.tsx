interface LiveAnnouncerProps {
  message: string;
}

/**
 * Centralized polite ARIA live region so async status updates announce
 * cleanly without interrupting focus or spamming screen readers.
 */
export function LiveAnnouncer({ message }: LiveAnnouncerProps) {
  return (
    <div role="status" aria-live="polite" aria-atomic="true" className="visually-hidden">
      {message}
    </div>
  );
}
