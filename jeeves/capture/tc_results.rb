# frozen_string_literal: true

# Write the results of the tests of Ruby's JSON-LD implementation.
#
# Ruby loads this file in the container, before the test harness `script/tc`. The harness reports no reason of a
# failure, so this file reads the variables of `run_tc` each time that method ends.

require 'English'
require 'json'

# Collect the results of the harness, and write them when it ends.
module TestResults
  # The report shows less than this.
  LIMIT = 50_000
  @results = []

  module_function

  def watch(method)
    TracePoint.new(:return) { |trace| add(trace.binding) }.enable(target: method)
  end

  def add(variables)
    manifest, test, outcome = %i[man tc result].map { |name| variables.local_variable_get(name) }
    # The harness gives no result to a test of JSON-LD 1.0, and `untested` to a type of test that it does not know.
    return if [nil, 'untested'].include?(outcome)

    @results << { test: "#{manifest}#{test.id}", outcome: outcome, **(outcome == 'failed' ? reason(variables) : {}) }
  end

  def reason(variables)
    error = variables.local_variable_get(:e)
    return { error: to_utf8("#{error.class}: #{error.message}") } if error

    output = variables.local_variable_get(:output)
    { output: to_utf8(output.is_a?(String) ? output : to_json(output)) }
  end

  def to_json(output)
    # A wrong number can be infinite.
    JSON.pretty_generate(output, allow_nan: true, max_nesting: 0)
  rescue StandardError
    output.inspect
  end

  def to_utf8(text)
    text.encode('UTF-8', invalid: :replace, undef: :replace).scrub[0, LIMIT]
  end

  def write
    File.write(ENV.fetch('RESULTS'), JSON.generate(@results)) unless @results.empty?
  end
end

# The harness defines its methods after this file.
class Object
  def self.method_added(name)
    super
    TestResults.watch(instance_method(name)) if name == :run_tc
  end
end

# A harness that stops early, even with `exit 0`, must not leave results.
at_exit { TestResults.write if $ERROR_INFO.nil? }
