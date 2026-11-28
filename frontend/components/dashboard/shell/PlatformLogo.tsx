import Image from "next/image";

import { ar } from "@/lib/copy/ar";

/** The horizontal lockup's proportions (brand-identity/logos/svg/belgomla-horizontal-primary.svg, D115). */
const LOCKUP = { width: 5357, height: 1217 };

/**
 * D116: BelGomla's logo lockup (D115: the «الكرتونة» mark beside the wordmark, Ink with the orange nuqta) where the
 * dashboard names the platform: the sidebar's head and the sign-in pages. The file is the identity's own SVG, copied
 * to public/brand; `height` sets the size and the width follows. Served as is (an SVG needs no optimising).
 */
export function PlatformLogo({ height, className }: { height: number; className?: string }) {
  return (
    <Image
      src="/brand/belgomla-horizontal-primary.svg"
      alt={ar.appName}
      width={Math.round((LOCKUP.width / LOCKUP.height) * height)}
      height={height}
      unoptimized
      preload
      className={className}
    />
  );
}
