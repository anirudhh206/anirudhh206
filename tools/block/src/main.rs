//! CLI used by the workflow.
//!
//!   profile-block step   <state.json> <incoming.json> <block.svg> <notices.json>
//!   profile-block render <state.json> <block.svg>

use profile_block::chain::{step, Submission};
use profile_block::model::ChainState;
use profile_block::render::block_svg;
use std::fs;
use std::path::Path;
use std::process::ExitCode;

fn load_state(path: &Path) -> Result<ChainState, String> {
    if !path.exists() {
        return Ok(ChainState::default());
    }
    let raw = fs::read_to_string(path).map_err(|e| format!("reading {}: {e}", path.display()))?;
    serde_json::from_str(&raw).map_err(|e| format!("parsing {}: {e}", path.display()))
}

fn write_file(path: &Path, contents: &str) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| format!("creating {}: {e}", parent.display()))?;
    }
    fs::write(path, contents).map_err(|e| format!("writing {}: {e}", path.display()))
}

fn run_step(state_path: &Path, incoming_path: &Path, svg_path: &Path, notices_path: &Path) -> Result<(), String> {
    let mut state = load_state(state_path)?;
    let raw = fs::read_to_string(incoming_path).map_err(|e| format!("reading {}: {e}", incoming_path.display()))?;
    let submissions: Vec<Submission> =
        serde_json::from_str(&raw).map_err(|e| format!("parsing {}: {e}", incoming_path.display()))?;

    let submitted = submissions.len();
    let notices = step(&mut state, submissions);

    let state_json = serde_json::to_string_pretty(&state).map_err(|e| format!("serialising state: {e}"))?;
    let notices_json = serde_json::to_string_pretty(&notices).map_err(|e| format!("serialising notices: {e}"))?;
    write_file(state_path, &(state_json + "\n"))?;
    write_file(svg_path, &block_svg(&state))?;
    write_file(notices_path, &(notices_json + "\n"))?;
    println!(
        "submissions={submitted} block={} packed_in_block={} mempool={} notices={}",
        state.latest_block.height,
        state.latest_block.transactions.len(),
        state.mempool.len(),
        notices.len()
    );
    Ok(())
}

fn run_render(state_path: &Path, svg_path: &Path) -> Result<(), String> {
    let state = load_state(state_path)?;
    write_file(svg_path, &block_svg(&state))?;
    println!("rendered block {}", state.latest_block.height);
    Ok(())
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let result = match args.iter().map(String::as_str).collect::<Vec<_>>().as_slice() {
        ["step", state, incoming, svg, notices] => {
            run_step(Path::new(state), Path::new(incoming), Path::new(svg), Path::new(notices))
        }
        ["render", state, svg] => run_render(Path::new(state), Path::new(svg)),
        _ => Err("usage: profile-block step <state> <incoming> <svg> <notices> | render <state> <svg>".into()),
    };
    match result {
        Ok(()) => ExitCode::SUCCESS,
        Err(message) => {
            eprintln!("error: {message}");
            ExitCode::FAILURE
        }
    }
}
