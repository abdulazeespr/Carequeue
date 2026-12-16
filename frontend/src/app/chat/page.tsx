"use client";

import { SignedIn } from "@/features/auth/SignedIn";
import { ChatPanel } from "@/features/chat/ChatPanel";

export default function Chat() {
  return (
    <SignedIn role="user" loginPath="/login">
      {() => <ChatPanel />}
    </SignedIn>
  );
}
