/**
 * Add what a failed test returned to the EARL report of jsonld.js.
 *
 * Mocha loads this file in the container, before the tests. The test harness adds an assertion without
 * the reason of a failure, and then gives the error to Mocha.
 */
const {createRequire} = require('node:module');

const requireTested = createRequire(`${process.cwd()}/`);
const EarlReport = requireTested('./tests/earl-report.js');
const Runnable = requireTested('mocha/lib/runnable');

const LIMIT = 20000;
let failedResult = null;

const addAssertion = EarlReport.prototype.addAssertion;
EarlReport.prototype.addAssertion = function(test, pass, options) {
  addAssertion.call(this, test, pass, options);
  failedResult = pass ? null : this._report.subjectOf.at(-1)['earl:result'];
  return this;
};

const run = Runnable.prototype.run;
Runnable.prototype.run = function(callback) {
  // A test that takes too long has no assertion of its own.
  failedResult = null;
  return run.call(this, error => {
    if(error && failedResult) {
      describe(failedResult, error);
    }
    failedResult = null;
    callback(error);
  });
};

function describe(result, error) {
  if(error.actual === undefined) {
    result['earl:info'] = shorten(`${error.name}: ${error.message}`);
  } else {
    result['prov:value'] = shorten(toText(error.actual));
  }
}

function toText(actual) {
  return typeof actual === 'string' ? actual : String(JSON.stringify(actual, null, 2));
}

function shorten(text) {
  // The cut can split a character, and the check refuses a report with half of one.
  const start = text.slice(0, LIMIT).toWellFormed();
  return text.length > LIMIT ? `${start}\n…` : start;
}
