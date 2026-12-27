import React from "react";
import {
    ArrowRight,
    ArrowUpRight,
    Play,
    Box,
    ShieldCheck,
    Activity,
    Cpu,
    Layers,
    GitBranch,
    Terminal,
    ExternalLink,
} from "lucide-react";
import { ArticleCard } from "../components/ArticleCard";
import { MermaidDiagram } from "../components/MermaidDiagram";

interface HomePageProps {
    onNavigate: (path: string) => void;
    onOpenModelViewer: () => void;
}

export const HomePage: React.FC<HomePageProps> = ({
    onNavigate,
    onOpenModelViewer,
}) => {
    const coreArchitectureMermaid = `flowchart TB
    subgraph Layer0["1. Readings"]
        T1["Simulator, recorded flight or CAN bus"] --> SV["Sensor check"]
    end

    subgraph Layer1["2. Digital twin"]
        SV --> RES["Expected values and residuals"]
        PM["Engine model, tuned to this engine"] --> RES
        SV --> OBS["State observer and virtual sensors"]
    end

    subgraph Layer2["3. Detection and diagnosis"]
        RES --> FH["Three detectors, drift and novelty channels"]
        FH --> DIAG["Bayesian diagnosis"]
    end

    subgraph Layer3["4. Remaining life and mission"]
        RES --> RUL["Time to limit, remaining life with 95 % range"]
        DIAG --> ME["Mission outlook, glide and divert"]
        RUL --> ME
    end

    subgraph Layer4["5. Screens"]
        ME --> GCS["Operator ground station"]
        DIAG --> TWIN["3D twin of five engines"]
    end`;

    return (
        <div className="min-h-screen bg-[#f6f5f3] text-[#1c1917] font-sans">
            <div className="max-w-[1280px] mx-auto bg-[#fafaf9] sm:border-x border-stone-200/90 shadow-xs relative">
                {/* 1. HERO SECTION (Extend Architectural Technical Style) */}
                <section className="relative border-b border-stone-200 bg-stone-50/80 pt-16 pb-20 px-4 sm:px-6 lg:px-12">
                    {/* Subtle corner registration marks */}
                    <div
                        aria-hidden="true"
                        className="size-1.5 rounded-full bg-stone-300 absolute top-3 left-3"
                    />
                    <div
                        aria-hidden="true"
                        className="size-1.5 rounded-full bg-stone-300 absolute top-3 right-3"
                    />
                    <div
                        aria-hidden="true"
                        className="size-1.5 rounded-full bg-stone-300 absolute bottom-3 left-3"
                    />
                    <div
                        aria-hidden="true"
                        className="size-1.5 rounded-full bg-stone-300 absolute bottom-3 right-3"
                    />

                    <div className="max-w-4xl mx-auto flex flex-col items-center text-center space-y-6">
                        {/* Technical Metadata Pill */}
                        <div className="flex flex-wrap items-center justify-center gap-x-2.5 gap-y-1 px-3 py-1 rounded-[2px] border border-stone-300 bg-white text-stone-700 font-mono text-[11px] uppercase tracking-wider">
                            <span className="inline-flex items-center gap-1.5">
                                <span className="size-2 rounded-full bg-blue-600 animate-pulse" />
                                <span>DRDO SIH PS-26054</span>
                            </span>
                            <span className="text-stone-300 hidden sm:inline">
                                |
                            </span>
                            <span>MALE UAV PROPULSION HEALTH</span>
                            <span className="text-stone-300 hidden sm:inline">
                                |
                            </span>
                            <span className="hidden sm:inline">
                                REAL-TIME DIGITAL TWIN
                            </span>
                        </div>

                        {/* Overline & Main Title */}
                        <div className="space-y-3">
                            <span className="block font-mono text-xs uppercase tracking-[0.14em] text-stone-500 font-semibold">
                                PROJECT ANUMAAN
                            </span>
                            <h1 className="text-2xl sm:text-4xl md:text-5xl lg:text-6xl font-bold tracking-tight text-stone-950 leading-[1.15]">
                                A digital twin for the piston engines of long-endurance drones
                            </h1>
                        </div>

                        {/* Technical Abstract */}
                        <p className="max-w-3xl text-sm sm:text-base md:text-lg text-stone-600 font-normal leading-relaxed">
                            ANUMAAN knows what a healthy engine should read at every moment of a flight. When the real readings stop matching, it finds the likely cause and says what that means for the mission. It works for five UAV piston engines.
                        </p>

                        {/* Tactile Action Buttons */}
                        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3 pt-2 w-full sm:w-auto">
                            <button
                                onClick={() =>
                                    onNavigate(
                                        "technical/01-introducing-ps26054",
                                    )
                                }
                                className="btn-extend-primary"
                            >
                                <span>Read the docs</span>
                                <ArrowRight size={14} />
                            </button>
                            <button
                                onClick={onOpenModelViewer}
                                className="btn-extend-tactile"
                            >
                                <Box size={14} />
                                <span>Open the 3D engine</span>
                            </button>
                        </div>
                    </div>
                </section>

                {/* 1.5 ARCHITECTURAL HONESTY GUARANTEE */}
                <div className="border-b border-stone-200 bg-emerald-50/50 px-4 sm:px-6 lg:px-12 py-5">
                    <div className="max-w-4xl mx-auto flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                        <div className="flex items-start gap-3">
                            <ShieldCheck className="size-5 text-emerald-700 shrink-0 mt-0.5" />
                            <div className="space-y-0.5">
                                <span className="font-mono text-[10px] uppercase tracking-wider text-emerald-900 font-bold block">
                                    The diagnosis is never told which fault we started
                                </span>
                                <p className="text-xs text-stone-700 leading-relaxed font-sans">
                                    When we start a fault, only the physics changes: fuel flow, friction, an air leak. The Unscented Kalman Filter and the Bayesian classifier run at 20 Hz and see <strong>only noisy simulated sensor telemetry</strong>. They have to work out the cause and the faulty part from the difference between measured and expected readings (<code className="text-stone-900 font-mono text-[11px] bg-white px-1 py-0.5 rounded border border-stone-300">r = y - ŷ</code>), and an automated test scans the code to keep it that way (<code className="text-stone-900 font-mono text-[11px] bg-white px-1 py-0.5 rounded border border-stone-300">test_no_truth_leak.py</code>).
                                </p>
                            </div>
                        </div>
                        <span className="px-2 py-0.5 rounded border border-emerald-600/30 bg-white font-mono text-[10px] font-semibold text-emerald-800 uppercase tracking-wider shrink-0">
                            Checked by a test
                        </span>
                    </div>
                </div>

                {/* 2. TWO PRIMARY SECTIONS (The Two Architectural Portals) */}
                <section className="py-16 px-4 sm:px-6 lg:px-12 border-b border-stone-200">
                    <div className="mb-10 flex flex-col md:flex-row md:items-end justify-between gap-4">
                        <div>
                            <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                [01]
                            </span>
                            <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                Where would you like to start?
                            </h2>
                        </div>
                        <p className="text-xs text-stone-500 font-mono max-w-md">
                            How it works, or how we built it.
                        </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        {/* SECTION 01: TECHNICAL DOCUMENTATION */}
                        <div
                            onClick={() =>
                                onNavigate("technical/01-introducing-ps26054")
                            }
                            className="extend-card-corner-dots group relative flex flex-col justify-between p-8 rounded-[2px] border border-stone-300 bg-white hover:border-stone-400 hover:shadow-xs transition-all cursor-pointer"
                        >
                            <div className="space-y-5">
                                <div className="flex items-center justify-between border-b border-stone-100 pb-3">
                                    <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-stone-600 font-bold bg-stone-100 border border-stone-200 px-2.5 py-0.5 rounded-[2px]">
                                        HOW IT WORKS
                                    </span>
                                    <span className="font-mono text-[10px] text-stone-400 font-medium">
                                        25 ARTICLES
                                    </span>
                                </div>

                                <div className="space-y-2">
                                    <h3 className="text-2xl font-bold text-stone-950 group-hover:text-stone-700 transition-colors tracking-tight">
                                        TECHNICAL DOCUMENTATION
                                    </h3>
                                    <p className="text-xs font-mono text-stone-500 uppercase tracking-wider">
                                        Physics Models · Telemetry Ingest · Fault Diagnostics · Prognostics
                                    </p>
                                    <p className="text-sm text-stone-600 leading-relaxed pt-1">
                                        Follow a reading from the engine to a decision: the physics, the CAN bus, fault diagnosis, remaining life and mission reliability.
                                    </p>
                                </div>

                                {/* Subsystem Highlights List */}
                                <div className="p-3 bg-stone-50 border border-stone-200 rounded-[2px] space-y-1.5 font-mono text-[11px] text-stone-700">
                                    <div className="flex items-center gap-2">
                                        <span className="size-1.5 rounded-full bg-stone-900" />
                                        <span>
                                            Physics: air path, combustion, propeller, heat and oil for five engines
                                        </span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <span className="size-1.5 rounded-full bg-stone-900" />
                                        <span>
                                            Telemetry: sensor checks, CAN bus and state estimation
                                        </span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <span className="size-1.5 rounded-full bg-stone-900" />
                                        <span>
                                            Diagnosis: Bayesian fault isolation, remaining life with a 95 % range
                                        </span>
                                    </div>
                                </div>
                            </div>

                            <div className="pt-6 mt-6 border-t border-stone-100 flex items-center justify-between font-mono text-xs text-stone-900 font-semibold uppercase tracking-wider group-hover:text-stone-700">
                                <span>Read the technical docs</span>
                                <ArrowRight
                                    size={15}
                                    className="transition-transform group-hover:translate-x-1"
                                />
                            </div>
                        </div>

                        {/* SECTION 02: OUR SIH JOURNEY */}
                        <div
                            onClick={() => onNavigate("journey")}
                            className="extend-card-corner-dots group relative flex flex-col justify-between p-8 rounded-[2px] border border-stone-300 bg-white hover:border-stone-400 hover:shadow-xs transition-all cursor-pointer"
                        >
                            <div className="space-y-5">
                                <div className="flex items-center justify-between border-b border-stone-100 pb-3">
                                    <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-stone-600 font-bold bg-stone-100 border border-stone-200 px-2.5 py-0.5 rounded-[2px]">
                                        HOW WE BUILT IT
                                    </span>
                                    <span className="font-mono text-[10px] text-stone-400 font-medium">
                                        SIH 2026
                                    </span>
                                </div>

                                <div className="space-y-2">
                                    <h3 className="text-2xl font-bold text-stone-950 group-hover:text-stone-700 transition-colors tracking-tight">
                                        OUR SIH JOURNEY
                                    </h3>
                                    <p className="text-xs font-mono text-stone-500 uppercase tracking-wider">
                                        College Lab · DRDO Pune Visit · Sleepless Nights · Live Demo
                                    </p>
                                    <p className="text-sm text-stone-600 leading-relaxed pt-1">
                                        Late-night chai, maths bugs we couldn't explain, a visit to DRDO in Pune, and showing a live 3D engine to our college evaluators.
                                    </p>
                                </div>

                                {/* Subsystem Highlights List */}
                                <div className="p-3 bg-stone-50 border border-stone-200 rounded-[2px] space-y-1.5 font-mono text-[11px] text-stone-700">
                                    <div className="flex items-center gap-2">
                                        <span className="size-1.5 rounded-full bg-emerald-600" />
                                        <span>
                                            2 Sept: Field visit to DRDO R&amp;DE (Engrs) Pune
                                        </span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <span className="size-1.5 rounded-full bg-emerald-600" />
                                        <span>
                                            Hostel nights: coding physics until 4 AM
                                        </span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <span className="size-1.5 rounded-full bg-emerald-600" />
                                        <span>
                                            College round: Selected at RSCOE incubation center
                                        </span>
                                    </div>
                                </div>
                            </div>

                            <div className="pt-6 mt-6 border-t border-stone-100 flex items-center justify-between font-mono text-xs text-stone-900 font-semibold uppercase tracking-wider group-hover:text-stone-700">
                                <span>Read our story</span>
                                <ArrowRight
                                    size={15}
                                    className="transition-transform group-hover:translate-x-1"
                                />
                            </div>
                        </div>
                    </div>
                </section>

                {/* 3. SYSTEM DEMONSTRATION VIDEO (Embedded Architectural Player) */}
                <section className="py-16 px-4 sm:px-6 lg:px-12 border-b border-stone-200 bg-stone-100/40">
                    <div className="max-w-5xl mx-auto space-y-6">
                        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
                            <div>
                                <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                    [VIDEO]
                                </span>
                                <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                    See it running
                                </h2>
                                <p className="text-xs text-stone-600 mt-1">
                                    We walk through the flight deck, start a fault and find it on the 3D engine.
                                </p>
                            </div>
                            <a
                                href="https://youtu.be/L97JAlS9Z7c"
                                target="_blank"
                                rel="noopener noreferrer"
                                className="btn-extend-tactile shrink-0"
                            >
                                <Play size={13} className="text-red-600" fill="currentColor" />
                                <span>Open in YouTube</span>
                                <ArrowUpRight size={13} />
                            </a>
                        </div>

                        {/* Video Window Chrome Frame */}
                        <div className="rounded-lg border border-stone-300 bg-white overflow-hidden shadow-xs">
                            {/* Window Title Bar */}
                            <div className="flex items-center justify-between px-4 py-2.5 bg-stone-100 border-b border-stone-200 font-mono text-[11px] text-stone-600">
                                <div className="flex items-center gap-2">
                                    <span className="size-2.5 rounded-full bg-stone-300 inline-block" />
                                    <span className="size-2.5 rounded-full bg-stone-300 inline-block" />
                                    <span className="size-2.5 rounded-full bg-stone-300 inline-block" />
                                    <span className="ml-2 font-medium text-stone-800">ANUMAAN System Demonstration · Flight Deck &amp; 3D Twin Walkthrough (SIH 2026)</span>
                                </div>
                                <div className="flex items-center gap-2 text-[10px] text-stone-600 uppercase font-semibold">
                                    <span className="size-2 rounded-full bg-red-500 animate-pulse inline-block" />
                                    <span>YouTube 1080p</span>
                                </div>
                            </div>

                            {/* 16:9 Video Embed */}
                            <div className="relative aspect-video w-full bg-stone-950">
                                <iframe
                                    className="w-full h-full border-0"
                                    src="https://www.youtube-nocookie.com/embed/L97JAlS9Z7c?rel=0&amp;modestbranding=1"
                                    title="ANUMAAN System Demonstration Video"
                                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                                    allowFullScreen
                                />
                            </div>

                            {/* Video Metadata / Chapter Strip */}
                            <div className="px-4 py-3 bg-stone-50 border-t border-stone-200 flex flex-wrap items-center justify-between gap-3 text-xs font-mono text-stone-600">
                                <div className="flex items-center gap-3">
                                    <span className="font-semibold text-stone-800">In the video:</span>
                                    <span>20 Hz Multi-Physics Twin</span>
                                    <span>·</span>
                                    <span>Draco 3D Viewport Modes</span>
                                    <span>·</span>
                                    <span>Live Fault Injection</span>
                                    <span>·</span>
                                    <span>Glide Cone &amp; Derate Advisory</span>
                                </div>
                                <a
                                    href="https://youtu.be/L97JAlS9Z7c"
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-stone-900 underline font-semibold hover:text-stone-700"
                                >
                                    youtu.be/L97JAlS9Z7c ↗
                                </a>
                            </div>
                        </div>
                    </div>
                </section>

                {/* 4. TECHNICAL SNAPSHOT (Contiguous Paneled Metrics Bar) */}
                <section className="py-12 border-b border-stone-200 bg-stone-50/50 px-4 sm:px-6 lg:px-12">
                    <div className="space-y-6">
                        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                            <div>
                                <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                    [02]
                                </span>
                                <h2 className="text-xl sm:text-2xl font-bold text-stone-900 mt-1 tracking-tight">
                                    ANUMAAN in numbers
                                </h2>
                            </div>
                            <p className="text-xs text-stone-500 font-mono max-w-md">
                                Taken from the running code, its tests, engine manuals and type certificates.
                            </p>
                        </div>

                        {/* Contiguous Paneled Metric Bar */}
                        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 divide-y lg:divide-y-0 lg:divide-x divide-stone-200 border border-stone-200 bg-white rounded-[2px] overflow-hidden">
                            {[
                                {
                                    label: "UPDATE RATE", val: "20 Hz", sub: "All screens from one state",
                                },
                                {
                                    label: "FLEET PROFILES",
                                    val: "5 Engines",
                                    sub: "Rotax 912/914/915, AE300, VRDE",
                                },
                                {
                                    label: "FAULT LIBRARY", val: "44 Faults", sub: "37 engine, 7 sensor",
                                },
                                {
                                    label: "REMAINING LIFE", val: "95 % range", sub: "Never a single figure",
                                },
                                {
                                    label: "MISSION OUTLOOK", val: "Limit reached?", sub: "4,000 simulated missions",
                                },
                                {
                                    label: "ENGINE LINK", val: "CAN bus", sub: "Simulator or external engine",
                                },
                            ].map((stat, i) => (
                                <div
                                    key={i}
                                    className="p-4 bg-white flex flex-col justify-between"
                                >
                                    <span className="block font-mono text-[9px] uppercase tracking-[0.1em] text-stone-500 font-semibold">
                                        {stat.label}
                                    </span>
                                    <span className="block font-mono text-2xl font-bold text-stone-950 mt-1 tabular-nums">
                                        {stat.val}
                                    </span>
                                    <span className="block text-[11px] text-stone-500 mt-0.5">
                                        {stat.sub}
                                    </span>
                                </div>
                            ))}
                        </div>

                        {/* Two Runtimes Architecture Note */}
                        <div className="p-4 bg-white border border-stone-200 rounded-[2px] flex flex-col md:flex-row items-start md:items-center justify-between gap-4 text-xs">
                            <div className="flex items-center gap-3">
                                <span className="size-2 rounded-full bg-emerald-600"></span>
                                <span className="font-mono font-semibold uppercase text-stone-900">
                                    One engine state for every screen:
                                </span>
                                <span className="text-stone-600">
                                    The server calculates each engine once. The console, the ground station, the 3D twin and Blender all read the same result.
                                </span>
                            </div>
                            <button
                                onClick={() =>
                                    onNavigate(
                                        "technical/04-system-architecture",
                                    )
                                }
                                className="font-mono text-[11px] text-stone-900 hover:underline uppercase shrink-0 font-semibold"
                            >
                                How it fits together →
                            </button>
                        </div>
                    </div>
                </section>

                {/* 4. FEATURED ENGINEERING ARTICLE (Extend Hero Card Pattern) */}
                <section className="py-16 px-4 sm:px-6 lg:px-12 border-b border-stone-200">
                    <div className="mb-8 flex flex-col md:flex-row md:items-end justify-between gap-4">
                        <div>
                            <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                [03]
                            </span>
                            <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                A good page to start with
                            </h2>
                        </div>
                        <span className="font-mono text-xs text-stone-500 font-semibold">
                            TECHNICAL / 06
                        </span>
                    </div>

                    <div className="extend-card-corner-dots border border-stone-300 rounded-[2px] bg-white p-6 sm:p-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
                        <div className="lg:col-span-7 space-y-4">
                            <div className="flex items-center gap-2">
                                <span className="font-mono text-[10px] uppercase tracking-wider bg-stone-100 text-stone-700 px-2 py-0.5 rounded-[2px] border border-stone-300 font-semibold">
                                    PHYSICS &amp; COMBUSTION
                                </span>
                                <span className="text-stone-300">|</span>
                                <span className="font-mono text-[10px] text-stone-500 uppercase">
                                    FIVE ENGINES, ONE MODEL
                                </span>
                            </div>

                            <h3 className="text-2xl sm:text-3xl font-bold text-stone-950 tracking-tight leading-snug">
                                Engine Physics: Why a Simulated Fault Looks Like a Real One
                            </h3>

                            <p className="text-sm text-stone-600 leading-relaxed">
                                A fault changes a physical parameter, never a reading. Weak combustion in one cylinder makes its exhaust colder, costs power and raises the half-order vibration, because the equations of the engine say so. Readings that move together are what lets the diagnosis tell causes apart.
                            </p>

                            <dl className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-2">
                                <div className="p-3 border border-stone-200 rounded-[2px] bg-stone-50">
                                    <dt className="font-mono text-[9px] uppercase tracking-wider text-stone-500">
                                        Firing Order
                                    </dt>
                                    <dd className="font-mono text-lg font-bold text-stone-900 mt-1">
                                        1-4-2-3
                                    </dd>
                                    <dd className="text-[10px] text-stone-500">
                                        Boxer-4 720° cycle
                                    </dd>
                                </div>
                                <div className="p-3 border border-stone-200 rounded-[2px] bg-stone-50">
                                    <dt className="font-mono text-[9px] uppercase tracking-wider text-stone-500">
                                        Bore × Stroke
                                    </dt>
                                    <dd className="font-mono text-lg font-bold text-stone-900 mt-1">
                                        84 × 61 mm
                                    </dd>
                                    <dd className="text-[10px] text-stone-500">
                                        1,352 cm³ displacement
                                    </dd>
                                </div>
                                <div className="p-3 border border-stone-200 rounded-[2px] bg-stone-50">
                                    <dt className="font-mono text-[9px] uppercase tracking-wider text-stone-500">
                                        Take-off Power
                                    </dt>
                                    <dd className="font-mono text-lg font-bold text-stone-900 mt-1">
                                        73.5 kW
                                    </dd>
                                    <dd className="text-[10px] text-stone-500">
                                        at 5,800 rpm
                                    </dd>
                                </div>
                            </dl>

                            <div className="pt-4 flex flex-wrap items-center gap-3">
                                <button
                                    onClick={() =>
                                        onNavigate(
                                            "technical/06-engine-physics",
                                        )
                                    }
                                    className="btn-extend-primary"
                                >
                                    <span>Read Full Article</span>
                                    <ArrowRight size={14} />
                                </button>
                                <button
                                    onClick={onOpenModelViewer}
                                    className="btn-extend-tactile"
                                >
                                    <Box size={14} />
                                    <span>View Engine CAD</span>
                                </button>
                            </div>
                        </div>

                        <div className="lg:col-span-5 relative bg-stone-100 border border-stone-200 rounded-[2px] overflow-hidden shadow-xs group">
                            <div className="relative overflow-hidden bg-stone-900">
                                <img
                                    src="/assets/lineup/rotax_912is_sport.jpg"
                                    alt="Rotax 912 iS Sport aero-piston digital twin"
                                    className="w-full h-auto object-cover group-hover:scale-[1.02] transition-transform duration-500 ease-out"
                                />
                                <div className="absolute top-3 right-3 flex items-center gap-1.5 px-2 py-1 bg-stone-900/80 backdrop-blur-xs border border-white/20 rounded-[2px] text-white font-mono text-[10px] uppercase tracking-wider">
                                    <span className="size-1.5 rounded-full bg-emerald-400 animate-pulse" />
                                    <span>Primary Twin Ref</span>
                                </div>
                            </div>
                            <div className="p-3.5 bg-stone-50 border-t border-stone-200 text-[11px] font-mono text-stone-600 flex items-center justify-between">
                                <div>
                                    <span className="font-bold text-stone-900 block">Rotax 912 iS Sport · 100 hp Flat-4</span>
                                    <span className="text-[10px] text-stone-500">1,352 cm³ · Dual FADEC EFI · Boxer Layout</span>
                                </div>
                                <button
                                    onClick={onOpenModelViewer}
                                    className="px-2.5 py-1 bg-stone-900 hover:bg-stone-800 text-white rounded-[2px] text-[10px] uppercase tracking-wider font-semibold transition-colors flex items-center gap-1"
                                >
                                    <Box size={12} />
                                    <span>Inspect 3D</span>
                                </button>
                            </div>
                        </div>
                    </div>
                </section>

                {/* 5. CORE ARCHITECTURE DIAGRAM */}
                <section className="py-16 px-4 sm:px-6 lg:px-12 border-b border-stone-200 bg-stone-50/50">
                    <div className="space-y-6">
                        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                            <div>
                                <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                    [04]
                                </span>
                                <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                    From a reading to a decision
                                </h2>
                            </div>
                            <p className="text-xs text-stone-600 max-w-lg">
                                The path follows the six layers of the OSA-CBM standard, from incoming readings and crank-angle physics to novelty detection, Bayesian diagnosis and mission reliability.
                            </p>
                        </div>

                        <MermaidDiagram
                            chart={coreArchitectureMermaid}
                            caption="Figure 1: From a reading to a decision."
                        />
                    </div>
                </section>

                {/* 6. SELECTED TECHNICAL ARTICLES (Extend Benchmarks Cards Grid) */}
                <section className="py-16 px-4 sm:px-6 lg:px-12 border-b border-stone-200">
                    <div className="mb-10 flex flex-col md:flex-row md:items-end justify-between gap-4">
                        <div>
                            <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                [05]
                            </span>
                            <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                More to read
                            </h2>
                        </div>
                        <button
                            onClick={() =>
                                onNavigate("technical/01-introducing-ps26054")
                            }
                            className="btn-extend-tactile"
                        >
                            <span>View All 25 Articles</span>
                            <ArrowRight size={13} />
                        </button>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {/* Card 1: Sparse Novelty Coding */}
                        <ArticleCard
                            category="AI / ML NOVELTY"
                            title="Bio-Inspired Sparse Novelty Coding (FlyHash)"
                            description="One of three detectors, modelled on how a fruit fly recognises a new smell. It learns from healthy running only and matches a standard statistical detector."
                            slug="technical/10-bio-inspired-sparse-novelty-coding"
                            metrics={[
                                {
                                    label: "TICK FREQUENCY",
                                    value: "20 Hz",
                                    subtext: "Continuous per-tick",
                                },
                                {
                                    label: "ENCODING",
                                    value: "FlyHash",
                                    subtext: "Neuromorphic sparse",
                                },
                            ]}
                            specs={[
                                {
                                    label: "Algorithm",
                                    value: "Size-aware sparse random projection (FlyHash)",
                                },
                                {
                                    label: "Feature Input",
                                    value: "Calibrated physics residuals",
                                },
                                {
                                    label: "Honesty Note",
                                    value: "An established method, applied to engine readings",
                                },
                            ]}
                            sources={[
                                {
                                    title: "backend/detect/scorers.py",
                                    meta: "Per-tick detector",
                                },
                                {
                                    title: "Science 2017, PNAS 2018", meta: "The published method",
                                },
                            ]}
                            onNavigate={onNavigate}
                        />

                        {/* Card 2: Bayesian Fault Diagnosis */}
                        <ArticleCard
                            category="DIAGNOSTICS"
                            title="Bayesian Fault Diagnosis &amp; Isolability"
                            description="Compares the pattern of all residuals with every known fault and gives probabilities, the cylinder, the severity and the alternatives. The recommended action comes from a fixed table, never from generated text."
                            slug="technical/11-fault-diagnosis"
                            metrics={[
                                {
                                    label: "FAULT LIBRARY", value: "44 Faults", subtext: "37 engine, 7 sensor",
                                },
                                {
                                    label: "RECOMMENDED ACTION", value: "Fixed table", subtext: "Each with its source",
                                },
                            ]}
                            specs={[
                                {
                                    label: "Taxonomy",
                                    value: "Ranked Failure Modes",
                                },
                                {
                                    label: "Evidence Input",
                                    value: "Channel-level residual threshold exceedances",
                                },
                                {
                                    label: "Action Output",
                                    value: "ATA-Chapter Directive & Checklist",
                                },
                            ]}
                            sources={[
                                {
                                    title: "backend/diagnose/isolator.py", meta: "Bayesian diagnosis",
                                },
                                {
                                    title: "backend/diagnose/directive.py", meta: "Action and ATA chapter",
                                },
                            ]}
                            onNavigate={onNavigate}
                        />

                        {/* Card 3: Vibration Order Tracking */}
                        <ArticleCard
                            category="SIGNAL PROCESSING"
                            title="Vibration Orders"
                            description="Vibration counted per crankshaft turn instead of per second. A weak cylinder, a worn bearing, the propeller and the gearbox each have their own order."
                            slug="technical/12-vibration-analysis"
                            metrics={[
                                {
                                    label: "UNIT", value: "mm/s per order", subtext: "Independent of speed",
                                },
                                {
                                    label: "USED FOR", value: "Alarms, diagnosis", subtext: "Like every other reading",
                                },
                            ]}
                            specs={[
                                {
                                    label: "Harmonics",
                                    value: "Half order, 1X, firing order, propeller, gear mesh",
                                },
                                {
                                    label: "Differentiator",
                                    value: "An order stays in place when the speed changes",
                                },
                            ]}
                            sources={[
                                {
                                    title: "backend/sim/vibration.py", meta: "Vibration model",
                                },
                                {
                                    title: "backend/dsp/order_tracker.py", meta: "Orders from a waveform",
                                },
                            ]}
                            onNavigate={onNavigate}
                        />

                        {/* Card 4: Degradation & Conformal RUL */}
                        <ArticleCard
                            category="PROGNOSTICS"
                            title="Remaining Useful Life"
                            description="Two answers: when a reading will reach its limit if the trend goes on, and how many flight hours are left, as a range with 95 % target coverage."
                            slug="technical/14-remaining-useful-life"
                            metrics={[
                                {
                                    label: "FIRST ANSWER", value: "Time to limit", subtext: "From the present trend",
                                },
                                {
                                    label: "SECOND ANSWER", value: "Hours left", subtext: "Conformal 95 % range",
                                },
                            ]}
                            specs={[
                                {
                                    label: "Components",
                                    value: "Temperatures, pressures and wear processes",
                                },
                                {
                                    label: "Output",
                                    value: "A range; planning uses its lower end",
                                },
                            ]}
                            sources={[
                                {
                                    title: "backend/prognose/rul_service.py", meta: "Remaining life",
                                },
                                {
                                    title: "backend/evaluation/conformal.py",
                                    meta: "Calibration suite",
                                },
                            ]}
                            onNavigate={onNavigate}
                        />

                        {/* Card 5: Monte Carlo Mission Reliability */}
                        <ArticleCard
                            category="MISSION RELIABILITY"
                            title="Mission Outlook"
                            description="Will a limit be reached before the mission ends, which parts carry extra load, and which airfield is in glide range if the engine stops."
                            slug="technical/17-mission-reliability"
                            metrics={[
                                {
                                    label: "METHOD", value: "Monte Carlo", subtext: "4,000 simulated missions",
                                },
                                {
                                    label: "TERRAIN", value: "Copernicus", subtext: "30 m elevation data",
                                },
                            ]}
                            specs={[
                                {
                                    label: "Failure rate", value: "Published in-flight statistics (ATSB)",
                                },
                                {
                                    label: "Atmosphere Model",
                                    value: "Standard atmosphere, hot and cold days",
                                },
                                {
                                    label: "Action",
                                    value: "Continue, reduce power, replan or divert",
                                },
                            ]}
                            sources={[
                                {
                                    title: "backend/mission/outlook.py", meta: "Limit and failure outlook",
                                },
                                {
                                    title: "backend/mission/executive.py",
                                    meta: "Flies the mission profile",
                                },
                            ]}
                            onNavigate={onNavigate}
                        />

                        {/* Card 6: 3D Twin & Simulation */}
                        <ArticleCard
                            category="3D TWIN &amp; SIMULATION"
                            title="The 3D Digital Twin"
                            description="Five engines in the browser, with four views and live temperatures. The part named by the diagnosis lights up. Blender holds the master models."
                            slug="technical/18-3d-digital-twin"
                            metrics={[
                                {
                                    label: "FORMAT",
                                    value: "Draco GLB",
                                    subtext: "Compressed for the web",
                                },
                                {
                                    label: "PLATFORMS",
                                    value: "5 Engines",
                                    subtext: "Rotax, Austro, VRDE",
                                },
                            ]}
                            specs={[
                                {
                                    label: "Highlighting",
                                    value: "The faulty part lights up",
                                },
                                {
                                    label: "Synchronization",
                                    value: "WebSocket telemetry stream",
                                },
                            ]}
                            sources={[
                                {
                                    title: "frontend/src/components/viewer3d/", meta: "3D viewer",
                                },
                                {
                                    title: "assets/web/engines/", meta: "Engine models",
                                },
                            ]}
                            onNavigate={onNavigate}
                        />
                    </div>
                </section>

                {/* 7. DATASET / RESEARCH FEATURE */}
                <section className="py-16 px-4 sm:px-6 lg:px-12 border-b border-stone-200 bg-stone-50/50">
                    <div className="space-y-8">
                        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                            <div>
                                <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                    [06]
                                </span>
                                <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                    What we tested it on
                                </h2>
                            </div>
                            <button
                                onClick={() =>
                                    onNavigate("technical/15-dataset-strategy")
                                }
                                className="btn-extend-tactile"
                            >
                                <span>Explore Dataset Strategy</span>
                                <ArrowRight size={13} />
                            </button>
                        </div>

                        {/* Visual ML Pipeline */}
                        <div className="p-6 bg-white border border-stone-300 rounded-[2px]">
                            <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-stone-500 font-semibold block mb-4">
                                From raw data to a checked result
                            </span>
                            <div className="grid grid-cols-1 md:grid-cols-5 gap-3 text-center">
                                {[
                                    {
                                        step: "01. RAW DATASET",
                                        desc: "Own engine simulator plus public data",
                                        label: "Simulator / C-MAPSS / ACES",
                                    },
                                    {
                                        step: "02. PREPROCESSING",
                                        desc: "Measured minus expected, calibrated per engine",
                                        label: "Physics Residuals",
                                    },
                                    {
                                        step: "03. REPRESENTATION",
                                        desc: "Fly-inspired, Mahalanobis and largest-deviation scorers",
                                        label: "Anomaly Detection",
                                    },
                                    {
                                        step: "04. MODEL INFERENCE",
                                        desc: "Bayesian comparison and conformal ranges",
                                        label: "Diagnosis and Life",
                                    },
                                    {
                                        step: "05. VALIDATION",
                                        desc: "Unseen engines, several seeds, a baseline each time",
                                        label: "Labelled Evidence",
                                    },
                                ].map((pipe, i) => (
                                    <div
                                        key={i}
                                        className="p-3 border border-stone-200 rounded-[2px] bg-stone-50 flex flex-col justify-between"
                                    >
                                        <span className="font-mono text-[10px] text-stone-700 font-semibold">
                                            {pipe.step}
                                        </span>
                                        <span className="font-sans font-bold text-xs text-stone-900 my-1">
                                            {pipe.label}
                                        </span>
                                        <span className="text-[10px] text-stone-500">
                                            {pipe.desc}
                                        </span>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Verified Dataset Comparison Table */}
                        <div className="border border-stone-300 rounded-[2px] bg-white overflow-x-auto shadow-xs">
                            <table className="w-full text-left border-collapse text-xs">
                                <thead>
                                    <tr className="border-b border-stone-200 bg-stone-100 font-mono text-[10px] text-stone-700 uppercase tracking-wider">
                                        <th className="p-3.5 font-semibold">
                                            Evidence
                                        </th>
                                        <th className="p-3.5 font-semibold">
                                            Dataset
                                        </th>
                                        <th className="p-3.5 font-semibold">
                                            Domain &amp; Platform
                                        </th>
                                        <th className="p-3.5 font-semibold">
                                            What we use it for
                                        </th>
                                        <th className="p-3.5 font-semibold">
                                            Target Subsystem
                                        </th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-stone-100 font-sans">
                                    <tr>
                                        <td className="p-3.5 font-mono font-semibold text-stone-900">
                                            SIMULATION
                                        </td>
                                        <td className="p-3.5 font-bold text-stone-900">
                                            ANUMAAN engine simulator
                                        </td>
                                        <td className="p-3.5 text-stone-600">
                                            Five UAV piston engines
                                        </td>
                                        <td className="p-3.5 text-stone-600">
                                            Every fault, diagnosis and remaining-life result
                                        </td>
                                        <td className="p-3.5 font-mono text-stone-800">
                                            Full pipeline
                                        </td>
                                    </tr>
                                    <tr>
                                        <td className="p-3.5 font-mono font-semibold text-stone-900">
                                            PUBLIC_PROXY
                                        </td>
                                        <td className="p-3.5 font-bold text-stone-900">
                                            NASA C-MAPSS
                                        </td>
                                        <td className="p-3.5 text-stone-600">
                                            Simulated turbofan run-to-failure
                                        </td>
                                        <td className="p-3.5 text-stone-600">
                                            Checks the remaining-life method against a baseline
                                        </td>
                                        <td className="p-3.5 font-mono text-stone-800">
                                            Remaining Useful Life
                                        </td>
                                    </tr>
                                    <tr>
                                        <td className="p-3.5 font-mono font-semibold text-stone-900">
                                            REAL_FLIGHT
                                        </td>
                                        <td className="p-3.5 font-bold text-stone-900">
                                            NASA ACES
                                        </td>
                                        <td className="p-3.5 text-stone-600">
                                            Altus II UAV (Rotax 914), real flights
                                        </td>
                                        <td className="p-3.5 text-stone-600">
                                            Checks engine limits and false alarms on real sensors
                                        </td>
                                        <td className="p-3.5 font-mono text-stone-800">
                                            Limits and Detection
                                        </td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </section>

                {/* 8. SIH JOURNEY FEATURE (Field Notebook Style) */}
                <section className="py-16 px-4 sm:px-6 lg:px-12">
                    <div className="mb-8 flex flex-col md:flex-row md:items-end justify-between gap-4">
                        <div>
                            <span className="font-mono text-[10px] uppercase tracking-[0.14em] text-stone-500 font-semibold block">
                                [07]
                            </span>
                            <h2 className="text-2xl sm:text-3xl font-bold text-stone-900 mt-1 tracking-tight">
                                Our SIH journey
                            </h2>
                            <p className="text-xs text-stone-500 mt-1 max-w-2xl">
                                Late nights, a lot of canteen chai, the 2 Sept visit to DRDO Pune, and the college round.
                            </p>
                        </div>
                        <button
                            onClick={() =>
                                onNavigate("journey/01-the-engineering-story")
                            }
                            className="btn-extend-tactile"
                        >
                            <span>Read Our Story</span>
                            <ArrowRight size={13} />
                        </button>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        {/* Chapter 01 Card */}
                        <div className="extend-card-corner-dots p-6 sm:p-7 border border-stone-300 rounded-[2px] bg-white space-y-4">
                            <div className="flex items-center justify-between border-b border-stone-100 pb-3">
                                <span className="font-mono text-[10px] uppercase tracking-wider bg-stone-100 px-2 py-0.5 rounded-[2px] border border-stone-200 text-stone-700 font-semibold">
                                    CHAPTER 01
                                </span>
                                <span className="font-mono text-xs text-stone-400">
                                    DRDO VISIT
                                </span>
                            </div>
                            <h3 className="text-xl font-bold text-stone-950 tracking-tight">
                                From an Empty Screen to a Working Twin
                            </h3>
                            <p className="text-xs text-stone-600 leading-relaxed">
                                Six of us picked a UAV engine problem from DRDO, visited R&amp;DE (Engrs) in Pune on 2nd September, and spent weeks of late nights turning textbook maths into a working 3D twin.
                            </p>
                            <div className="p-3.5 bg-stone-50 border-l-2 border-stone-800 rounded-[2px] text-xs space-y-1">
                                <span className="font-mono text-[10px] text-stone-600 uppercase font-semibold block">
                                    At DRDO Pune
                                </span>
                                <p className="text-stone-700 italic">
                                    &ldquo;Walking up to the DRDO gates in Pune made everything real. This was not just a college project for grades; it was about building something that could genuinely safeguard a multi-crore military UAV.&rdquo;
                                </p>
                            </div>
                            <button
                                onClick={() =>
                                    onNavigate(
                                        "journey/01-the-engineering-story",
                                    )
                                }
                                className="btn-extend-tactile w-full justify-between"
                            >
                                <span>Read Chapter 01: Our Story &amp; DRDO Visit</span>
                                <ArrowRight size={13} />
                            </button>
                        </div>

                        {/* Chapter 02 Card */}
                        <div className="extend-card-corner-dots p-6 sm:p-7 border border-stone-300 rounded-[2px] bg-white space-y-4">
                            <div className="flex items-center justify-between border-b border-stone-100 pb-3">
                                <span className="font-mono text-[10px] uppercase tracking-wider bg-stone-100 px-2 py-0.5 rounded-[2px] border border-stone-200 text-stone-700 font-semibold">
                                    CHAPTER 02
                                </span>
                                <span className="font-mono text-xs text-stone-400">
                                    COLLEGE ROUND
                                </span>
                            </div>
                            <h3 className="text-xl font-bold text-stone-950 tracking-tight">
                                Facing the Evaluators: College Round to Grand Finale
                            </h3>
                            <p className="text-xs text-stone-600 leading-relaxed">
                                Nerves outside the RSCOE incubation centre, live failures instead of slides in front of senior faculty, and being selected to represent our institute.
                            </p>
                            <div className="p-3.5 bg-stone-50 border-l-2 border-stone-800 rounded-[2px] text-xs space-y-1">
                                <span className="font-mono text-[10px] text-stone-600 uppercase font-semibold block">
                                    Live Demonstration at RSCOE
                                </span>
                                <p className="text-stone-700 italic">
                                    &ldquo;We skipped the 20-slide PowerPoint. We opened our laptop and told the professors: 'Pick any cylinder and trigger a fault.' Watching their reactions as the 3D model responded live was unforgettable.&rdquo;
                                </p>
                            </div>
                            <button
                                onClick={() =>
                                    onNavigate(
                                        "journey/02-preparing-for-evaluation",
                                    )
                                }
                                className="btn-extend-tactile w-full justify-between"
                            >
                                <span>Read Chapter 02: College Presentation &amp; Demo</span>
                                <ArrowRight size={13} />
                            </button>
                        </div>
                    </div>
                </section>
            </div>
        </div>
    );
};
