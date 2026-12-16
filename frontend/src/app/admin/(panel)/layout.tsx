"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { SignedIn } from "@/features/auth/SignedIn";

const PAGES = [
  { href: "/admin/doctors", label: "Doctors" },
  { href: "/admin/schedules", label: "Schedules" },
  { href: "/admin/bookings", label: "Bookings" },
];

export default function AdminLayout({ children }: { children: ReactNode }) {
  const path = usePathname();
  return (
    <SignedIn role="admin" loginPath="/admin/login">
      {() => (
        <>
          <nav className="mt-4 flex gap-4 border-b border-slate-300 pb-2 text-sm">
            {PAGES.map((page) => (
              <Link
                key={page.href}
                href={page.href}
                className={path === page.href ? "font-semibold" : "text-teal-700"}
              >
                {page.label}
              </Link>
            ))}
          </nav>
          {children}
        </>
      )}
    </SignedIn>
  );
}
