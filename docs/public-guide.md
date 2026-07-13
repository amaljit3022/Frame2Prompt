# Frame2Prompt public guide

Frame2Prompt is a local-first tool for turning authorised reference video into
editable, versioned prompt material. It helps an operator describe a scene and
export that description for use in a separate generation tool. It does not
generate video and it does not download or scrape media.

## Who it is for

Use Frame2Prompt when you own the footage, or have clear permission to analyse
it, and want a repeatable way to record the creative decisions behind a prompt.
The MVP is designed for local, single-operator use rather than a shared or
hosted production service.

## What the MVP does

1. Create a local project and upload an authorised video file.
2. Check its extension, size, and actual container with FFprobe.
3. Preserve the original while deriving a proxy, representative keyframes, and
   scene boundaries.
4. Create a SceneSpec for each detected scene, including local colour,
   lighting, and texture observations.
5. Edit the prompt-driving SceneSpec fields, compile a generic prompt, and
   retain prompt versions.
6. Export a scene and its prompt history as JSON or Markdown.

An optional reference photo can be stored locally as first-frame guidance. It
is never analysed semantically or sent to a provider by the MVP; attach it
manually in the generation tool you choose.

## Privacy and media handling

- Original media remains under operator-controlled local storage and is never
  modified by the pipeline.
- The application does not transmit media to cloud providers in its default
  configuration. Cloud VLM support is not implemented in this MVP.
- If a future cloud adapter is enabled, the upload API requires an explicit
  `cloud_transfer_confirmed=true` confirmation before frame bytes can be
  transferred.
- Logs use IDs, content hashes, stages, and safe failure reasons. They must not
  include media bytes, original-media paths, request bodies, or credentials.

## Important boundaries

The analysis is intentionally modest: local measurements are broad pixel
statistics, not semantic understanding. Scene detection may fall back to one
scene if the detector fails, and proxy generation may be skipped without a
retry. Review and correct the SceneSpec before relying on a compiled prompt.

The MVP does not provide authentication, multi-user collaboration, commercial
generation-provider integrations, source-media downloading, automatic
deletion, or a cloud-transfer UI. The authoritative, detailed list is in
[limitations](limitations.md).

## Getting started

Install Python 3.12–3.14, Node 22+, and FFmpeg/FFprobe. Then follow the
[quick start](../README.md#quick-start), open the API documentation at
`http://127.0.0.1:8000/docs`, and use the browser interface to create a project
and upload media. For a containerised local stack, use the README's Docker
instructions.

For deployment, database migrations, logs, and safe operational practices,
read the [operator guide](operations.md). Developers should start with
[contributing](../CONTRIBUTING.md) and the [architecture overview](architecture/overview.md).
