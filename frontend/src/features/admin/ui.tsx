import { useState, type ReactNode } from "react";

export const input = "rounded border border-slate-300 bg-white px-2 py-1 text-sm";
export const primary = "rounded bg-teal-700 px-3 py-1 text-sm font-medium text-white";
export const link = "text-sm text-teal-700 underline";

export function ErrorText({ children }: { children: string }) {
  return children ? (
    <p role="alert" className="mt-3 text-sm text-red-700">
      {children}
    </p>
  ) : null;
}

export function Table({ head, children }: { head: string[]; children: ReactNode }) {
  return (
    <div className="mt-4 overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-slate-300">
            {head.map((title, index) => (
              <th key={index} className="py-2 pr-3 font-medium">
                {title}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="[&_td]:py-2 [&_td]:pr-3 [&_tr]:border-b [&_tr]:border-slate-200">
          {children}
        </tbody>
      </table>
    </div>
  );
}

/** Asks for a second click, without a browser dialog. */
export function ConfirmButton({ label, onConfirm }: { label: string; onConfirm: () => void }) {
  const [asking, setAsking] = useState(false);
  if (!asking) {
    return (
      <button className={link} onClick={() => setAsking(true)}>
        {label}
      </button>
    );
  }
  return (
    <span className="space-x-2">
      <button
        className="text-sm font-medium text-red-700 underline"
        onClick={() => {
          setAsking(false);
          onConfirm();
        }}
      >
        Confirm {label.toLowerCase()}
      </button>
      <button className={link} onClick={() => setAsking(false)}>
        Keep
      </button>
    </span>
  );
}
