import { describe, it, expect } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import CommandPalette from './CommandPalette';

const ENGINES = [   // what GET /api/v1/engines returns (display names from configs/engines/*.json)
  { engine_id: 'rotax_912is', display_name: 'Rotax 912 iSc Sport' },
  { engine_id: 'austro_ae300', display_name: 'Austro Engine AE300' },
  { engine_id: 'vrde_jayem_2_2l', display_name: 'VRDE-Jayem 2.2L' },
];

const FAULTS = [    // what GET /api/v1/faults?engine= returns (configs/faults.json)
  { id: 'F14', name: 'BOOST_LEAK', scope: 'ENGINE' as const, description: 'Leak between compressor and intake' },
  { id: 'F23', name: 'OIL_PRESSURE_LOSS', scope: 'ENGINE' as const },
  { id: 'F01', name: 'IGNITION_MISFIRE', scope: 'CYLINDER' as const },
];

describe('CommandPalette component', () => {
  it('renders nothing when isOpen is false', () => {
    const html = renderToStaticMarkup(
      <CommandPalette
        isOpen={false}
        engines={ENGINES}
        onClose={() => {}}
        selectedEngineId="rotax_912is"
        onSelectEngine={() => {}}
        onSelectViewMode={() => {}}
        onOpenCanInspector={() => {}}
        onOpenConnectionModal={() => {}}
        onToggleVoice={() => {}}
      />
    );
    expect(html).toBe('');
  });

  it('renders commands across engines, views, faults, and controls when isOpen is true', () => {
    const html = renderToStaticMarkup(
      <CommandPalette
        isOpen={true}
        engines={ENGINES}
        faults={FAULTS}
        onClose={() => {}}
        selectedEngineId="rotax_912is"
        onSelectEngine={() => {}}
        onSelectViewMode={() => {}}
        onOpenCanInspector={() => {}}
        onOpenConnectionModal={() => {}}
        onToggleVoice={() => {}}
      />
    );

    // Engines
    expect(html).toContain('Rotax 912 iSc Sport');
    expect(html).toContain('VRDE-Jayem 2.2L');
    expect(html).toContain('Austro Engine AE300');

    // 3D Visual Modes
    expect(html).toContain('Solid CAD Surface');
    expect(html).toContain('X-Ray Internal View');
    expect(html).toContain('Thermal Pyrometry Heatmap');
    expect(html).toContain('Wireframe Structural Overlay');

    // Faults come from the registry list it is given, never from a list written in the palette
    expect(html).toContain('BOOST_LEAK');
    expect(html).toContain('OIL_PRESSURE_LOSS');
    expect(html).not.toContain('IGNITION_MISFIRE');      // cylinder fault: needs a cylinder, so not a one-key action
    expect(html).not.toContain('Wastegate');              // the old hard-coded (and wrong) fault titles are gone
    expect(html).toContain('Clear All Active Faults');

    // Avionics & CAN
    expect(html).toContain('Open Avionics CAN Bus &amp; FADEC Hub');
    expect(html).toContain('Telemetry Source: Switch to CAN Bus Link');

    // Footer shortcut
    expect(html).toContain('Ctrl+K');
  });
});
