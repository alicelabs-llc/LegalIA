import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "LegalIA · Suite Legal de Inteligencia Artificial (AliceLabs)",
  description: "Plataforma Integral de Inteligencia Artificial para Abogados y Firmas Jurídicas en Ecuador. Enjambre de 6 agentes, generación de demandas y análisis jurisprudencial.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
