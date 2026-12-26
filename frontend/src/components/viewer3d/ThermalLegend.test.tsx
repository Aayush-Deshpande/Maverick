import { describe, it, expect } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import ThermalLegend from './ThermalLegend';

describe('ThermalLegend HUD overlay', () => {
  it('renders cylinder CHT temperatures and limit indicators', () => {
    const readings = {
      CHT_1: 118.5,
      CHT_2: 122.0,
      CHT_3: 120.2,
      CHT_4: 136.4,
      EGT_1: 820.0,
      EGT_2: 835.0,
      EGT_3: 825.0,
      EGT_4: 840.0,
    };

    const html = renderToStaticMarkup(<ThermalLegend readings={readings} chtMax={135} egtMax={950} />);

    expect(html).toContain('Thermal Pyrometry (FLIR)');
    expect(html).toContain('118.5°C');
    expect(html).toContain('136.4°C');
    expect(html).toContain('840.0°C');
    expect(html).toContain('CYL 1');
    expect(html).toContain('CYL 4');
  });

  it('reads the names the server sends, and shows no limit it was not given', () => {
    const html = renderToStaticMarkup(<ThermalLegend readings={{ 'cht[1]': { value: 91.2 }, 'cht[2]': { value: 95.4 }, 'egt[1]': { value: 388 }, 'egt[2]': { value: 402.5 } }} />);
    expect(html).toContain('91.2°C');
    expect(html).toContain('95.4°C');
    expect(html).toContain('402.5°C');
    expect(html).not.toContain('Limit');
  });

  it('renders fallback when no telemetry readings are available', () => {
    const html = renderToStaticMarkup(<ThermalLegend readings={null} />);
    expect(html).toContain('Thermal Pyrometry (FLIR)');
    expect(html).toContain('NO DATA');
  });
});
