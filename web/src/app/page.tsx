"use client";

import { FormEvent, useRef, useState } from "react";

type Observation = { value: unknown; confidence?: number | null; source?: string; status?: string; evidence?: unknown[]; history?: Observation[] };
type Scene = { id: string; start_seconds: number; end_seconds: number; reference_image_path?: string | null; scene_spec: Record<string, Observation> };
type PromptAsset = { version: number; primary_prompt: string; concise_prompt: string; first_frame_guidance?: string | null; negative_constraints: string[]; unsupported_feature_warnings: string[]; uncertainty_warnings: string[] };
type FieldConfig = { key: string; label: string; list?: boolean; multiline?: boolean };

const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
const editorFields: FieldConfig[] = [
  { key: "scene_summary", label: "Scene summary", multiline: true }, { key: "subjects", label: "Subjects" }, { key: "environment", label: "Environment" }, { key: "props", label: "Props" }, { key: "composition", label: "Composition" }, { key: "shot_size", label: "Shot size" }, { key: "camera_angle", label: "Camera angle" }, { key: "camera_movement", label: "Camera movement" }, { key: "estimated_lens_class", label: "Estimated lens class" }, { key: "depth_of_field", label: "Depth of field" }, { key: "lighting", label: "Lighting" }, { key: "palette", label: "Palette" }, { key: "texture", label: "Texture" }, { key: "grading", label: "Grading" }, { key: "subject_motion", label: "Subject motion" }, { key: "environmental_motion", label: "Environmental motion" }, { key: "temporal_sequence", label: "Temporal sequence", multiline: true }, { key: "audio_observations", label: "Audio observations", multiline: true }, { key: "must_preserve", label: "Must preserve", list: true }, { key: "must_avoid", label: "Must avoid", list: true }, { key: "uncertain_observations", label: "Uncertain observations", multiline: true },
];

function asText(value: unknown): string { return Array.isArray(value) ? value.join(", ") : value == null ? "" : String(value); }
function draftFor(scene: Scene): Record<string, string> { return Object.fromEntries(editorFields.map(({ key }) => [key, asText(scene.scene_spec[key]?.value)])); }

function KeyframePreview({ scene }: { scene: Scene }) {
  const alt = `Representative frame for ${scene.start_seconds.toFixed(1)} to ${scene.end_seconds.toFixed(1)} seconds`;
  return <figure className="mt-5">
    {/* This is a private runtime API image, not a build-time or third-party asset. */}
    {/* eslint-disable-next-line @next/next/no-img-element */}
    <img src={`${apiBase}/scenes/${scene.id}/keyframe`} alt={alt} className="max-h-96 w-full rounded-lg border border-zinc-700 object-contain" />
    <figcaption className="mt-2 text-xs text-zinc-500">Representative keyframe used for the local palette, lighting, and texture measurements.</figcaption>
  </figure>;
}

export default function Home() {
  const [projectName, setProjectName] = useState("");
  const [projectId, setProjectId] = useState("");
  const [scenes, setScenes] = useState<Scene[]>([]);
  const [selected, setSelected] = useState<Scene | null>(null);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [prompt, setPrompt] = useState<PromptAsset | null>(null);
  const [status, setStatus] = useState("Create a project, then add an authorised local video.");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const referenceImageInputRef = useRef<HTMLInputElement>(null);

  async function selectScene(scene: Scene) {
    setSelected(scene); setDraft(draftFor(scene)); setPrompt(null);
    const response = await fetch(`${apiBase}/scenes/${scene.id}/prompts`);
    if (response.ok) setPrompt((await response.json())[0] ?? null);
  }
  async function createProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      const response = await fetch(`${apiBase}/projects`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: projectName }) });
      const project = await response.json();
      if (!response.ok) { setStatus(project.detail ?? "Project creation failed."); return; }
      setProjectId(project.id); setStatus(`Project “${project.name}” is ready.`);
    } catch { setStatus("Could not connect to the local API. Check that it is running."); }
  }
  async function upload(file: File) {
    if (!projectId) return;
    try {
      setStatus("Probing media, creating a proxy, detecting scenes, and extracting keyframes…");
      const body = new FormData(); body.append("file", file);
      const response = await fetch(`${apiBase}/projects/${projectId}/media`, { method: "POST", body }); const data = await response.json();
      if (!response.ok) { setStatus(data.detail ?? "Upload failed."); return; }
      setScenes(data.scenes); if (data.scenes[0]) await selectScene(data.scenes[0]);
      setStatus(`${data.scenes.length} scene(s) detected. Select one to edit its canonical SceneSpec.`);
    } catch { setStatus("Could not upload to the local API. Check that the Docker API is running."); }
  }
  async function attachReferenceImage(file: File) {
    if (!selected) return;
    try {
      const body = new FormData(); body.append("file", file);
      const response = await fetch(`${apiBase}/scenes/${selected.id}/reference-image`, { method: "POST", body });
      const scene = await response.json();
      if (!response.ok) { setStatus(scene.detail ?? "Reference photo upload failed."); return; }
      setSelected(scene); setScenes(scenes.map((item) => item.id === scene.id ? scene : item));
      setStatus("Reference photo attached locally. It will not be sent to any AI provider.");
    } catch { setStatus("Could not attach the reference photo. Check that the Docker API is running."); }
  }
  async function saveAndCompile() {
    if (!selected) return;
    const sceneSpec = structuredClone(selected.scene_spec);
    for (const field of editorFields) {
      const current = sceneSpec[field.key] ?? { value: null, history: [] };
      const value = field.list ? (draft[field.key] ?? "").split(",").map((item) => item.trim()).filter(Boolean) : draft[field.key] ?? "";
      if (asText(current.value) === asText(value)) continue;
      sceneSpec[field.key] = { value, confidence: 1, source: "user", status: "user-specified", evidence: [], history: current.value == null ? current.history ?? [] : [...(current.history ?? []), current] };
    }
    const saved = await fetch(`${apiBase}/scenes/${selected.id}/scene-spec`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ scene_spec: sceneSpec }) });
    if (!saved.ok) { setStatus("Could not save the SceneSpec."); return; }
    const response = await fetch(`${apiBase}/scenes/${selected.id}/prompts`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mode: "generic-cinematic-video", aspect_ratio: "16:9" }) });
    const asset = await response.json();
    if (!response.ok) { setStatus(asset.detail); return; }
    setSelected({ ...selected, scene_spec: sceneSpec }); setPrompt(asset); setStatus(`Prompt v${asset.version} compiled locally.`);
  }

  return <main className="mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-8 px-6 py-12">
    <header><p className="font-mono text-sm text-cyan-300">LOCAL-FIRST VIDEO ANALYSIS</p><h1 className="mt-2 text-4xl font-semibold tracking-tight">Frame2Prompt</h1><p className="mt-3 max-w-2xl text-zinc-400">Turn authorised reference footage into evidence-backed, editable cinematic prompt assets.</p></header>
    <section className="grid gap-4 rounded-xl border border-zinc-800 bg-zinc-900/70 p-5 md:grid-cols-[1fr_auto]"><form onSubmit={createProject} className="flex gap-3"><input aria-label="Project name" required value={projectName} onChange={(event) => setProjectName(event.target.value)} placeholder="Project name" className="min-w-0 flex-1 rounded-md border border-zinc-700 bg-zinc-950 px-3 py-2" /><button className="rounded-md bg-cyan-400 px-4 py-2 font-medium text-zinc-950">Create project</button></form><div><button type="button" disabled={!projectId} onClick={() => fileInputRef.current?.click()} className="rounded-md border border-cyan-400 px-4 py-2 text-center text-cyan-300 disabled:cursor-not-allowed disabled:border-zinc-700 disabled:text-zinc-500">Choose video</button><input ref={fileInputRef} aria-label="Upload authorised local video" disabled={!projectId} className="hidden" type="file" accept="video/mp4,video/quicktime,video/x-matroska,video/webm" onChange={(event) => event.target.files?.[0] && upload(event.target.files[0])} /><p className="mt-1 text-xs text-zinc-500">{projectId ? "MP4, MOV, MKV, or WebM" : "Create a project to enable upload"}</p></div></section>
    <p role="status" className="rounded-md border border-zinc-800 bg-zinc-950 px-4 py-3 text-sm text-zinc-300">{status}</p>
    <section className="grid gap-6 lg:grid-cols-[1.3fr_1fr]"><div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-5"><h2 className="font-semibold">Scene timeline</h2><div className="mt-5 flex min-h-28 items-center gap-2 rounded-lg bg-zinc-950 p-3">{scenes.length === 0 ? <p className="text-sm text-zinc-500">Your detected scenes will appear here.</p> : scenes.map((scene) => <button key={scene.id} onClick={() => void selectScene(scene)} className={`min-w-20 flex-1 rounded p-3 text-left text-sm ${selected?.id === scene.id ? "bg-cyan-400 text-zinc-950" : "bg-zinc-800 text-zinc-300"}`}><span className="block font-mono">{scene.start_seconds.toFixed(1)}–{scene.end_seconds.toFixed(1)}s</span><span className="mt-1 block opacity-75">Keyframe extracted</span></button>)}</div>{selected && <KeyframePreview scene={selected} />}</div>
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-5"><h2 className="font-semibold">SceneSpec editor</h2><p className="mt-2 text-sm text-zinc-400">Editing a measured field keeps its original observation in revision history.</p><div className="mt-4 grid gap-3 md:grid-cols-2">{editorFields.map((field) => <label key={field.key} className={`block text-sm text-zinc-400 ${field.multiline ? "md:col-span-2" : ""}`}><span>{field.label}{field.list ? " (comma-separated)" : ""}</span>{field.multiline ? <textarea aria-label={field.label} value={draft[field.key] ?? ""} onChange={(event) => setDraft({ ...draft, [field.key]: event.target.value })} disabled={!selected} className="mt-1 h-20 w-full rounded-md border border-zinc-700 bg-zinc-950 p-2 text-zinc-100" /> : <input aria-label={field.label} value={draft[field.key] ?? ""} onChange={(event) => setDraft({ ...draft, [field.key]: event.target.value })} disabled={!selected} className="mt-1 w-full rounded-md border border-zinc-700 bg-zinc-950 p-2 text-zinc-100" />}</label>)}</div><div className="mt-4 flex flex-wrap gap-3"><button disabled={!selected} onClick={saveAndCompile} className="rounded-md bg-cyan-400 px-4 py-2 font-medium text-zinc-950 disabled:opacity-40">Save & compile generic cinematic prompt</button><button type="button" disabled={!selected} onClick={() => referenceImageInputRef.current?.click()} className="rounded-md border border-cyan-400 px-4 py-2 text-cyan-300 disabled:opacity-40">Attach reference photo</button><input ref={referenceImageInputRef} aria-label="Attach reference photo" disabled={!selected} className="hidden" type="file" accept="image/jpeg,image/png,image/webp" onChange={(event) => event.target.files?.[0] && attachReferenceImage(event.target.files[0])} /></div><p className="mt-2 text-xs text-zinc-500">Reference photos remain local and are never sent to an AI provider automatically.</p></div></section>
    {prompt && selected && <section className="rounded-xl border border-cyan-900 bg-zinc-900/70 p-5"><div className="flex items-baseline justify-between"><h2 className="font-semibold">Compiled prompt asset</h2><span className="font-mono text-sm text-cyan-300">v{prompt.version}</span></div><label className="mt-4 block text-sm text-zinc-400">Primary prompt<textarea aria-label="Primary prompt" readOnly value={prompt.primary_prompt} className="mt-1 h-28 w-full rounded-md border border-zinc-700 bg-zinc-950 p-3 text-zinc-100" /></label><p className="mt-3 text-sm text-zinc-300"><span className="text-zinc-500">Concise:</span> {prompt.concise_prompt}</p>{prompt.first_frame_guidance && <p className="mt-2 text-sm text-cyan-100">First frame: {prompt.first_frame_guidance}</p>}{prompt.negative_constraints.length > 0 && <p className="mt-2 text-sm text-amber-200">Avoid: {prompt.negative_constraints.join(", ")}</p>}{[...prompt.unsupported_feature_warnings, ...prompt.uncertainty_warnings].map((warning) => <p key={warning} className="mt-2 text-sm text-amber-300">Warning: {warning}</p>)}<div className="mt-4 flex gap-3"><a href={`${apiBase}/scenes/${selected.id}/export.json`} className="rounded-md border border-cyan-400 px-3 py-2 text-sm text-cyan-300">Download JSON</a><a href={`${apiBase}/scenes/${selected.id}/export.md`} className="rounded-md border border-cyan-400 px-3 py-2 text-sm text-cyan-300">Download Markdown</a></div></section>}
  </main>;
}
