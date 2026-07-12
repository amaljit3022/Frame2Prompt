"use client";

import { FormEvent, useState } from "react";

type Observation = {
  value: unknown;
  confidence?: number | null;
  source?: string;
  status?: string;
  evidence?: unknown[];
};

type Scene = {
  id: string;
  start_seconds: number;
  end_seconds: number;
  keyframe_path: string;
  scene_spec: Record<string, Observation>;
};

const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export default function Home() {
  const [projectName, setProjectName] = useState("");
  const [projectId, setProjectId] = useState("");
  const [scenes, setScenes] = useState<Scene[]>([]);
  const [selected, setSelected] = useState<Scene | null>(null);
  const [summary, setSummary] = useState("");
  const [status, setStatus] = useState("Create a project, then add an authorised local video.");

  async function createProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      const response = await fetch(`${apiBase}/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: projectName }),
      });
      const project = await response.json();
      if (!response.ok) {
        setStatus(project.detail ?? "Project creation failed.");
        return;
      }
      setProjectId(project.id);
      setStatus(`Project “${project.name}” is ready.`);
    } catch {
      setStatus("Could not connect to the local API. Check that it is running.");
    }
  }

  async function upload(file: File) {
    if (!projectId) return;
    setStatus("Probing media, creating a proxy, detecting scenes, and extracting keyframes…");
    const body = new FormData();
    body.append("file", file);
    const response = await fetch(`${apiBase}/projects/${projectId}/media`, { method: "POST", body });
    const data = await response.json();
    if (!response.ok) {
      setStatus(data.detail ?? "Upload failed.");
      return;
    }
    setScenes(data.scenes);
    setSelected(data.scenes[0] ?? null);
    setStatus(`${data.scenes.length} scene(s) detected. Select one to edit its canonical SceneSpec.`);
  }

  async function saveAndCompile() {
    if (!selected) return;
    const sceneSpec = structuredClone(selected.scene_spec);
    sceneSpec.scene_summary = {
      value: summary,
      confidence: 1,
      source: "user",
      status: "user-specified",
      evidence: [],
    };
    await fetch(`${apiBase}/scenes/${selected.id}/scene-spec`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scene_spec: sceneSpec }),
    });
    const response = await fetch(`${apiBase}/scenes/${selected.id}/prompts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "generic-cinematic-video", aspect_ratio: "16:9" }),
    });
    const prompt = await response.json();
    setStatus(response.ok ? `Prompt v${prompt.version}: ${prompt.primary_prompt}` : prompt.detail);
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-8 px-6 py-12">
      <header>
        <p className="font-mono text-sm text-cyan-300">LOCAL-FIRST VIDEO ANALYSIS</p>
        <h1 className="mt-2 text-4xl font-semibold tracking-tight">Frame2Prompt</h1>
        <p className="mt-3 max-w-2xl text-zinc-400">Turn authorised reference footage into evidence-backed, editable cinematic prompt assets.</p>
      </header>

      <section className="grid gap-4 rounded-xl border border-zinc-800 bg-zinc-900/70 p-5 md:grid-cols-[1fr_auto]">
        <form onSubmit={createProject} className="flex gap-3">
          <input aria-label="Project name" required value={projectName} onChange={(event) => setProjectName(event.target.value)} placeholder="Project name" className="min-w-0 flex-1 rounded-md border border-zinc-700 bg-zinc-950 px-3 py-2" />
          <button className="rounded-md bg-cyan-400 px-4 py-2 font-medium text-zinc-950">Create project</button>
        </form>
        <label className={`cursor-pointer rounded-md border px-4 py-2 text-center ${projectId ? "border-cyan-400 text-cyan-300" : "border-zinc-700 text-zinc-500"}`}>
          Upload video
          <input aria-label="Upload authorised local video" disabled={!projectId} className="hidden" type="file" accept="video/mp4,video/quicktime,video/x-matroska,video/webm" onChange={(event) => event.target.files?.[0] && upload(event.target.files[0])} />
        </label>
      </section>

      <p role="status" className="rounded-md border border-zinc-800 bg-zinc-950 px-4 py-3 text-sm text-zinc-300">{status}</p>

      <section className="grid gap-6 lg:grid-cols-[1.3fr_1fr]">
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-5">
          <h2 className="font-semibold">Scene timeline</h2>
          <div className="mt-5 flex min-h-28 items-center gap-2 rounded-lg bg-zinc-950 p-3">
            {scenes.length === 0 ? <p className="text-sm text-zinc-500">Your detected scenes will appear here.</p> : scenes.map((scene) => <button key={scene.id} onClick={() => { setSelected(scene); setSummary(String(scene.scene_spec.scene_summary?.value ?? "")); }} className={`min-w-20 flex-1 rounded p-3 text-left text-sm ${selected?.id === scene.id ? "bg-cyan-400 text-zinc-950" : "bg-zinc-800 text-zinc-300"}`}><span className="block font-mono">{scene.start_seconds.toFixed(1)}–{scene.end_seconds.toFixed(1)}s</span><span className="mt-1 block opacity-75">Keyframe extracted</span></button>)}
          </div>
        </div>
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-5">
          <h2 className="font-semibold">SceneSpec editor</h2>
          <label className="mt-4 block text-sm text-zinc-400">Scene summary (user-specified values preserve prior inference history)</label>
          <textarea value={summary} onChange={(event) => setSummary(event.target.value)} disabled={!selected} className="mt-2 h-28 w-full rounded-md border border-zinc-700 bg-zinc-950 p-3" placeholder="Describe the selected scene…" />
          <button disabled={!selected} onClick={saveAndCompile} className="mt-3 rounded-md bg-cyan-400 px-4 py-2 font-medium text-zinc-950 disabled:opacity-40">Save & compile generic cinematic prompt</button>
        </div>
      </section>
    </main>
  );
}
