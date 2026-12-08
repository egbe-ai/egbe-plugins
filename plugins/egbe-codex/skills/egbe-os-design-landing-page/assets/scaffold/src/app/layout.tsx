import type { Metadata } from "next";
import { EgbeAnalytics } from "@/components/egbe-analytics";
import "./globals.css";

export const metadata: Metadata = {
  title: "Product",
  description: "Product homepage",
  // Placeholder; replace with the product's icon. Hosting serves no /favicon.ico.
  icons: {
    icon: "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23111827'/%3E%3C/svg%3E",
  },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        {children}
        <EgbeAnalytics />
      </body>
    </html>
  );
}
