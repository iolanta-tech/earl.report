/**
 * Stop if the results in `$RESULTS` do not have all failed tests: they omit a test that never ends.
 *
 * The argument is the exit code of Mocha, which is the number of failed tests, 255 at most.
 */
const failures = Number(process.argv[2]);
const reported = require(process.env.RESULTS).filter(({outcome}) => outcome === 'failed').length;
if(failures !== Math.min(reported, 255)) {
  console.error(`Mocha ended with ${failures}, but the results have ${reported} failed tests.`);
  process.exit(2);
}
