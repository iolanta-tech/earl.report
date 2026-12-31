# frozen_string_literal: true

# Write the results of the tests of Ruby's JSON-LD and YAML-LD implementations.
#
# Ruby loads this file in the container, before the test harness `script/tc`. The harness reports no reason of a
# failure, so this file reads the variables of `run_tc` each time that method ends.

require 'English'
require 'json'

# Collect the results of the harness, and write them when it ends.
module TestResults
  # The report shows less than this.
  LIMIT = 50_000
  # The YAML-LD harness uses the address that the test suite had before it moved.
  OLD_ADDRESS = 'https://json-ld.github.io/yaml-ld/'
  ADDRESS = 'https://w3c.github.io/yaml-ld/'
  @results = []

  module_function

  def watch(method)
    TracePoint.new(:return) { |trace| add(trace.binding) }.enable(target: method)
  end

  def add(variables)
    manifest, test, outcome = %i[man tc result].map { |name| variables.local_variable_get(name) }
    # The harness gives no result to a test of JSON-LD 1.0, and `untested` to a type of test that it does not know.
    return if [nil, 'untested'].include?(outcome)

    address = "#{manifest}#{test.id}".sub(OLD_ADDRESS, ADDRESS)
    @results << { test: address, outcome: outcome, **(outcome == 'failed' ? reason(variables) : {}) }
  end

  def reason(variables)
    error = variables.local_variable_get(:e)
    return { error: to_utf8("#{error.class}: #{error.message}") } if error && !misspelled_nil?(error)

    output = variables.local_variable_get(:output)
    { output: to_utf8(output.is_a?(String) ? output : to_json(output)) }
  end

  # The YAML-LD harness has the misspelled name `nnil` in a line that runs only if a negative test gives an output.
  # The test fails as it must, but the reason is that output, not the wrong name.
  def misspelled_nil?(error)
    error.is_a?(NameError) && error.name == :nnil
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
