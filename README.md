# ArchFlux Core

An open-source computational design, parametric facade optimization, and daylighting simulation library currently in active pre-release development for architects, structural engineers, and AEC researchers.

## Ecosystem Gap & Vision

Proprietary CAD, BIM, and environmental simulation suites often carry high licensing costs and closed workflows that slow down early-stage design exploration. **ArchFlux Core** is being built to provide a lightweight, scriptable, and open-source core that enables architects and engineers to evaluate daylighting performance, solar exposure, and parametric geometry variations earlier in the design process.

## Planned Capabilities

* **Parametric Geometry & Facade Analysis:** Clean data structures for evaluating shading louvers, glazing ratios, and modular facade components.
* **Daylighting & Solar Metrics:** Fast preliminary radiation and daylighting checks tailored to early conceptual iterations.
* **AEC & Scripting Interoperability:** Python-first design intended to integrate cleanly with computational workflows, BIM pipelines, and academic research tools.

## Roadmap (Pre-Release to v0.1)

* [x] Define core project scope, licensing model (MIT), and architectural workflow requirements
* [x] Build core geometry and solar/daylighting evaluation modules
* [x] Add automated unit tests, sample datasets, and CI workflows via GitHub Actions
* [ ] Publish initial `v0.1` release and package distribution on PyPI
* [ ] Publish contributor guidelines (`CONTRIBUTING.md`) and workflow tutorials for external contributors and university labs

## Open Source & Licensing

This project is released under the **MIT License** so practitioners, educators, and open-source developers can freely inspect, modify, and build upon it.# archflux-core
Open-source computational design and daylighting simulation core for architecture

## ArchFlux Studio (`studio/`)

This repository also contains **ArchFlux Studio**, a local, offline AI render studio for architectural renders and furniture product photography. It runs on ComfyUI with FLUX.2 klein and SAM3, and its UI and docs are in Turkish. See [`studio/README.md`](studio/README.md) for the tools, requirements and setup.
