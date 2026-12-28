/**
 * Make the test harness of jsonld.js write the results of its tests instead of its EARL report.
 *
 * Mocha loads this file in the container, before the tests. The harness adds a result without the reason
 * of a failure, and then gives the error to Mocha.
 */
const {createRequire} = require('node:module');

const requireTested = createRequire(`${process.cwd()}/`);
const EarlReport = requireTested('./tests/earl-report.js');
const Runnable = requireTested('mocha/lib/runnable');

// The report shows less than this.
const LIMIT = 50000;
const results = [];
let failed = null;

EarlReport.prototype.addAssertion = function(test, pass) {
  const result = {test: test['@id'], outcome: pass ? 'passed' : 'failed'};
  results.push(result);
  failed = pass ? null : result;
  return this;
};

// The harness writes this after the last test. Mocha gives no error for a test that fails after its time limit.
EarlReport.prototype.report = () => results.map(result =>
  result.outcome === 'passed' || 'output' in result || 'error' in result ?
    result : {...result, error: 'The test took too long.'});

const run = Runnable.prototype.run;
Runnable.prototype.run = function(callback) {
  // A test that takes too long has no result of its own.
  failed = null;
  return run.call(this, error => {
    if(error && failed) {
      Object.assign(failed, reason(error));
    }
    failed = null;
    callback(error);
  });
};

function reason(error) {
  if(error.actual === undefined) {
    return {error: `${error.name}: ${error.message}`.slice(0, LIMIT)};
  }
  const {actual} = error;
  const output = typeof actual === 'string' ? actual : String(JSON.stringify(actual, null, 2));
  return {output: output.slice(0, LIMIT)};
}
