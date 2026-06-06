import "./globals.css";

export const metadata = {
  title: "netfox-rollback-lab — netcode desync benchmark",
  description: "Rollback vs naive netcode under latency + packet loss.",
};

export default function RootLayout({ children }) {
  return (<html lang="en"><body>{children}</body></html>);
}
