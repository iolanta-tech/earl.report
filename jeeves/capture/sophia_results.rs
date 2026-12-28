//! Write the results of the tests of Sophia.
//!
//! This file replaces `bin/src/earl_report.rs` of <https://github.com/pchampin/sophia_testing>. The report of that
//! program does not have the output of a failed test, but the program writes that output to its standard error, which
//! must go to the file `$MESSAGES`.

use std::{collections::HashMap, env, fs};

use anyhow::{Context, Result, bail};
use serde_json::{Value, json};
use sophia_testing::report::*;

/// The report shows less than this.
const LIMIT: usize = 50_000;

/// What the implementation returned for a test, and what the test expects.
struct Mismatch<'a> {
    output: &'a str,
    expected: &'a str,
}

/// The second argument turns the address of a test in a manifest into its public address.
pub fn print_with<F>(report: TestReport, mut to_public_address: F) -> Result<()>
where
    F: FnMut(&str) -> String,
{
    let messages = fs::read_to_string(env::var("MESSAGES")?)?;
    let mismatches = read_mismatches(&messages);
    let mut results = vec![];
    for result in report.results() {
        let Some(test) = result.test() else {
            bail!("A test has no address: {}", result.title());
        };
        let mismatch = mismatches.get(test.as_str());
        let test = &to_public_address(test.as_str());
        results.extend(match result.outcome() {
            TestOutcome::Passed => Some(json!({"test": test, "outcome": "passed"})),
            TestOutcome::Failed(message) => Some(describe_failure(test, message, mismatch)),
            // The implementation returned an error for a test that expects an output.
            TestOutcome::CantTell(message) => Some(failure(test, "error", message)),
            // The parser of the implementation did not accept the input of a `fromRdf` test.
            TestOutcome::Untested(message) if message.starts_with("could not read") => {
                Some(failure(test, "error", message))
            }
            TestOutcome::Inapplicable(_) | TestOutcome::Untested(_) => None,
        });
    }
    fs::write(env::var("RESULTS")?, serde_json::to_string(&results)?).context("The results are not written.")
}

fn describe_failure(test: &str, message: &str, mismatch: Option<&Mismatch>) -> Value {
    let Some(Mismatch { output, expected }) = mismatch else {
        // The implementation accepted an input that must give an error. The message tells what it returned.
        return failure(test, "output", message);
    };
    let Ok(document) = serde_json::from_str::<Value>(output) else {
        return failure(test, "output", output);
    };
    // The program compares the text of numbers, so for it 1.23 and 1.23E0 are not equal.
    if serde_json::from_str::<Value>(expected).is_ok_and(|expected| expected == document) {
        return json!({"test": test, "outcome": "passed"});
    }
    failure(test, "output", &format!("{document:#}"))
}

fn failure(test: &str, reason: &str, text: &str) -> Value {
    let text: String = text.chars().take(LIMIT).collect();
    json!({"test": test, "outcome": "failed", reason: text})
}

fn read_mismatches(messages: &str) -> HashMap<&str, Mismatch<'_>> {
    messages
        .split("#### ")
        .filter_map(|message| {
            let (test, outputs) = message.split_once("\n\n# GOT\n ")?;
            let (output, expected) = outputs.split_once("\n\n# EXP\n ")?;
            // The log of later tests can follow. An expected JSON document is always in one line.
            let expected = expected.lines().next()?;
            Some((test, Mismatch { output: output.trim_end(), expected }))
        })
        .collect()
}
