import { useMemo } from 'react';
import qrcode from 'qrcode-generator';

/** A real, scannable QR code (qrcode-generator 2.0.4, MIT) drawn as SVG modules. */
export default function QrCode({ text, size = 96 }: { text: string; size?: number }) {
  const cells = useMemo(() => {
    const qr = qrcode(0, 'M');
    qr.addData(text);
    qr.make();
    const n = qr.getModuleCount();
    const dark: Array<[number, number]> = [];
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (qr.isDark(r, c)) dark.push([c, r]);
    return { n, dark };
  }, [text]);
  const quiet = 2;   // quiet-zone modules around the code
  const span = cells.n + quiet * 2;
  return (
    <svg width={size} height={size} viewBox={`0 0 ${span} ${span}`} shapeRendering="crispEdges" role="img"
      aria-label={`QR code for ${text}`}>
      <rect width={span} height={span} fill="#fff" />
      {cells.dark.map(([x, y]) => <rect key={`${x}-${y}`} x={x + quiet} y={y + quiet} width={1} height={1} fill="#000" />)}
    </svg>
  );
}
