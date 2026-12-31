---
"@context": urn:earl-report:context:decision
$type: Decision
title: Run untrusted implementations in Docker containers
status: decided
date: 2026-12-28
author: Anatoly Scherbakov
prerequisite:
  title: Build earl.report
  url: /project/decisions/build-earl-report.md
tags: [decision]
hide: [toc]
---

# Run untrusted implementations in Docker containers

{{ adr_metadata(date, status, prerequisite) }}

## :material-text-box-outline: Context

earl.report runs the test suites of specifications against implementations that other people wrote. Before this decision, the command `j pyld` ran [:fontawesome-brands-github: `digitalbazaar/pyld`](https://github.com/digitalbazaar/pyld), its dependencies and its test runner as an ordinary process of the user. Some implementations, such as [:fontawesome-brands-github: `digitalbazaar/jsonld.js`](https://github.com/digitalbazaar/jsonld.js), are in other languages. Tests may use the network, because implementations such as PyLD [load test files over HTTP](https://github.com/digitalbazaar/pyld/blob/c9a68bc3a150504bb0d602a7e71d7ee82619e17b/tests/runtests.py#L828-L833).

The commits are pinned, but a pinned commit can itself be compromised. [:simple-dependabot: Dependabot](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-version-updates) now proposes new commits. Updates wait seven days ([:fontawesome-brands-github: `dependabot.yml`](https://github.com/iolanta-tech/earl.report/blob/main/.github/dependabot.yml)), which lowers this risk but does not remove it. Compromised code can read credentials, change files and use the network. In continuous integration (CI), it could [reach the token and secrets of its job](https://docs.github.com/en/actions/concepts/security/compromised-runners).

The [earlier decision](/project/decisions/build-earl-report.md) requires containers for untrusted implementations and left the sandbox policy open.

### What a sandbox changes

Our measurement on one [:fontawesome-brands-linux: Linux](https://kernel.org/) machine on 28 December 2026, with a small probe and the PyLD test suite:

| Check | No sandbox | [Bubblewrap](https://github.com/containers/bubblewrap/blob/main/README.md) | [:fontawesome-brands-docker: Docker](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/) container |
|-------|------:|-----------:|-----------------:|
| Environment variables visible | 115 | 5 | 5 |
| `~/.ssh` is hidden | :x:{ title="Measured on 28 December 2026: could list it" } | :white_check_mark:{ title="Measured on 28 December 2026: could not list it" } | :white_check_mark:{ title="Measured on 28 December 2026: could not list it" } |
| Test suite folder is protected from writing | :x:{ title="Measured on 28 December 2026: could write in it" } | :white_check_mark:{ title="Measured on 28 December 2026: could not write in it" } | :white_check_mark:{ title="Measured on 28 December 2026: could not write in it" } |
| Tests passed | 1258 | 1256 (no network) :warning:{ title="The two failures needed the network" } | 1258 |

In this trial, the Docker container ran with network, as a non-root user with `--read-only --cap-drop ALL --security-opt no-new-privileges`, memory and process limits, read-only mounts of only the needed folders, and one writable output folder. Dependencies were installed beforehand and mounted read-only.

## :material-arrow-decision-outline: Decision

<table data-adr-comparison markdown="1">
  <tr markdown="span">
    <th scope="col">Alternative</th>
    <th scope="col" title="Can we use this option there?">:fontawesome-brands-linux: Linux machine</th>
    <th scope="col" title="Can we use this option there?">[:fontawesome-brands-apple: Mac](https://www.apple.com/mac/)</th>
    <th scope="col" title="Can we use this option there?">[:fontawesome-brands-github: GitHub-hosted runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)</th>
    <th scope="col" title="Is the implementation kept away from the kernel of the machine that runs it?">Separate from the host kernel</th>
    <th scope="col">Pro</th>
    <th scope="col">Contra</th>
    <th scope="col">Decision</th>
  </tr>
  <tr markdown="span">
    <th scope="row" class="chosen">[:fontawesome-brands-docker: Docker](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/) container</th>
    <td class="chosen">:white_check_mark:{ title="Measured on 28 December 2026" }</td>
    <td class="chosen">[:warning:{ title="Docker runs containers inside a Linux virtual machine" }](https://docs.docker.com/desktop/setup/install/mac-permission-requirements/ "Docker runs containers inside a Linux virtual machine") Linux VM</td>
    <td class="chosen">[:white_check_mark:{ title="Docker 29.4.2 is on the Ubuntu 26.04 image; a workflow step can call docker run; not run there" }](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2604-Readme.md "Docker 29.4.2 is on the Ubuntu 26.04 image; a workflow step can call docker run; not run there") [`ubuntu-latest`](https://github.com/actions/runner-images/blob/main/README.md)</td>
    <td class="chosen">[:warning:{ title="Linux shares its kernel; on a Mac the container is in a Linux VM, so the Mac kernel is separate" }](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/ "Linux shares its kernel; on a Mac the container is in a Linux VM, so the Mac kernel is separate") Mac only</td>
    <td class="chosen">Takes any language. Can [lock the file system](https://docs.docker.com/reference/cli/docker/container/run/). [Bowtie](https://docs.bowtie.report/en/latest/) runs implementations in containers ([:fontawesome-brands-github: `_containers.py`](https://github.com/bowtie-json-schema/bowtie/blob/546a81fecfedd572e71600ddc552de0612d6459b/bowtie/_containers.py#L204-L207)).</td>
    <td class="chosen">A policy that we write and maintain: copied files, user and limits. The Docker daemon [needs root unless rootless](https://docs.docker.com/engine/security/), and [only trusted users should control it](https://docs.docker.com/engine/security/).</td>
    <td class="chosen">:white_check_mark: Chosen</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Dedicated operating system user</th>
    <td class="not-selected">:question:{ title="Not verified" }</td>
    <td class="not-selected">:question:{ title="Not verified" }</td>
    <td class="not-selected">:question:{ title="Not verified" }</td>
    <td class="not-selected">:x:{ title="Runs as a process on the host kernel" }</td>
    <td class="not-selected">File permissions can hide your files and keys (our inference)</td>
    <td class="not-selected">Files that all users can read stay visible, and setup differs between Linux and Mac (our inference)</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Docker container with [gVisor](https://gvisor.dev/docs/)</th>
    <td class="not-selected">[:warning:{ title="Needs Linux 5.9+ on x86_64 or ARM64" }](https://gvisor.dev/docs/user_guide/install/ "Needs Linux 5.9+ on x86_64 or ARM64") Linux 5.9+</td>
    <td class="not-selected">[:question:{ title="Not verified: gVisor requires Linux" }](https://gvisor.dev/docs/user_guide/install/ "Not verified: gVisor requires Linux")</td>
    <td class="not-selected">:question:{ title="Not verified" }</td>
    <td class="not-selected">[:warning:{ title="Has its own application kernel in user space" }](https://gvisor.dev/docs/ "Has its own application kernel in user space")</td>
    <td class="not-selected">Stronger isolation, as a [container runtime](https://gvisor.dev/docs/)</td>
    <td class="not-selected">[Incomplete Linux compatibility and slower system calls](https://gvisor.dev/docs/)</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="not-selected">Virtual machine or microVM: an ordinary Linux VM, [Firecracker](https://github.com/firecracker-microvm/firecracker/blob/main/README.md) or [Docker Sandboxes](https://docs.docker.com/ai/sandboxes/)</th>
    <td class="not-selected">[:warning:{ title="Needs hardware virtualization such as KVM; Docker Sandboxes also need Ubuntu 24.04+" }](https://docs.docker.com/ai/sandboxes/install/ "Needs hardware virtualization such as KVM; Docker Sandboxes also need Ubuntu 24.04+") [KVM](https://www.linux-kvm.org/page/Main_Page); Sandboxes: [Ubuntu 24.04+](https://docs.docker.com/ai/sandboxes/install/)</td>
    <td class="not-selected">[:warning:{ title="An ordinary Linux VM also runs on a Mac; Docker Sandboxes need macOS 14+ on Apple silicon" }](https://docs.docker.com/ai/sandboxes/install/ "An ordinary Linux VM also runs on a Mac; Docker Sandboxes need macOS 14+ on Apple silicon") [Linux VM](https://docs.podman.io/en/latest/markdown/podman-machine.1.html); Sandboxes: macOS 14+, Apple silicon</td>
    <td class="not-selected">:question:{ title="Not verified" }</td>
    <td class="not-selected">[:white_check_mark:{ title="A hypervisor gives it a separate kernel" }](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/ "A hypervisor gives it a separate kernel")</td>
    <td class="not-selected">Takes any language. [A hardware boundary](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/) isolates better than a container.</td>
    <td class="not-selected">An image to maintain and a slower start (our inference). Docker Sandboxes are [made for coding agents](https://docs.docker.com/ai/sandboxes/) and [need a Docker sign-in](https://docs.docker.com/ai/sandboxes/get-started/).</td>
    <td class="not-selected">:material-minus-circle-outline: Not selected</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="excl">Keep running directly on the machine</th>
    <td class="excl">:white_check_mark:{ title="Measured on 28 December 2026" }</td>
    <td class="excl">:white_check_mark:{ title="Our inference: an ordinary process; not run on a Mac" }</td>
    <td class="excl">:white_check_mark:{ title="Our inference: a workflow step can run the command; not run there" }</td>
    <td class="excl">:x:{ title="Runs as a process on the host kernel" }</td>
    <td class="excl">Nothing to install</td>
    <td class="excl hot">Gives no protection (measured above)</td>
    <td class="excl">:x: No protection</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="excl">[Bubblewrap](https://github.com/containers/bubblewrap/blob/main/README.md)</th>
    <td class="excl">:white_check_mark:{ title="Measured on 28 December 2026" }</td>
    <td class="excl hot">[:x:{ title="Built on Linux namespaces" }](https://github.com/containers/bubblewrap/blob/main/README.md "Built on Linux namespaces")</td>
    <td class="excl">[:question:{ title="Not verified on ubuntu-latest (26.04); Ubuntu 23.10 and 24.04 restrict the namespaces that it needs" }](https://discourse.ubuntu.com/t/understanding-apparmor-user-namespace-restriction/58007 "Not verified on ubuntu-latest (26.04); Ubuntu 23.10 and 24.04 restrict the namespaces that it needs")</td>
    <td class="excl">[:x:{ title="Uses namespaces of the host kernel" }](https://github.com/containers/bubblewrap/blob/main/README.md "Uses namespaces of the host kernel")</td>
    <td class="excl">[Unprivileged users can build a sandbox](https://github.com/containers/bubblewrap/blob/main/README.md), without a root daemon. Works with PyLD (measured).</td>
    <td class="excl">[A policy that we write and maintain](https://github.com/containers/bubblewrap/blob/main/README.md)</td>
    <td class="excl">:x: Does not work on a Mac</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="excl">[:simple-webassembly: WebAssembly](https://webassembly.org/) with [WASI](https://wasi.dev/) (WebAssembly System Interface)</th>
    <td class="excl">:question:{ title="Not verified" }</td>
    <td class="excl">:question:{ title="Not verified" }</td>
    <td class="excl">:question:{ title="Not verified" }</td>
    <td class="excl">:question:{ title="Not verified" }</td>
    <td class="excl">[Runtimes are sandboxed](https://docs.python.org/3/library/intro.html#webassembly-platforms), with limited access to the host</td>
    <td class="excl hot">[:fontawesome-brands-python: CPython on WASI](https://docs.python.org/3/library/intro.html#webassembly-platforms) cannot start processes and has limited sockets. We infer that WASI does not suit arbitrary implementations.</td>
    <td class="excl">:x: Does not suit arbitrary implementations (our inference)</td>
  </tr>
  <tr markdown="span">
    <th scope="row" class="excl">Only on GitHub-hosted runners, never on a user's machine</th>
    <td class="excl">:x:{ title="This option never runs on a user's machine" }</td>
    <td class="excl">:x:{ title="This option never runs on a user's machine" }</td>
    <td class="excl">:white_check_mark:{ title="The only place it runs" }</td>
    <td class="excl">[:warning:{ title="Separate from your machine: a new virtual machine for each job, except on single-CPU runners" }](https://docs.github.com/en/actions/reference/runners/github-hosted-runners "Separate from your machine: a new virtual machine for each job, except on single-CPU runners")</td>
    <td class="excl">Nothing runs on your machine</td>
    <td class="excl hot">Users cannot repeat a run on their own machine, against the [project goal](/index.md)</td>
    <td class="excl">:x: Users cannot repeat a run</td>
  </tr>
</table>

Each implementation runs in a **Docker container**, on a user's machine and in CI.

The container gets no home folder, no inherited variables and no access to any folder of the host. It gets a copy of the files in the implementation and suite checkouts, without `.git` and without the files that Git ignores. So keep no secrets in other files there. The network stays open.

A CI job that runs an implementation must run that container on a GitHub-hosted Linux runner. It must get a [read-only token and no secrets](https://docs.github.com/en/actions/reference/security/secure-use), and stay separate from the publishing job.

Reasons:

- Unlike Bubblewrap, it also works on a Mac.
- Compared with a virtual machine, there is less to maintain and it starts quicker (our inference).
- Docker passed all PyLD tests in our measurement.

The price: on Linux, isolation is weaker than with a virtual machine.

gVisor can be added later as a stricter runtime where Linux allows it.

## :material-arrow-right-bold-outline: Consequences

- Running an implementation requires Docker. Without it, the commands of the implementations, such as `j pyld`, refuse to run.
- The container installs the dependencies and runs the tests, so package build code runs in the container too.
- The implementation's code runs only in the container, also to read the version of its language. Git on the host reads the checkout to name its revision and list its files, and obeys the checkout's own Git configuration. So use only checkouts that Git cloned, not folders from other people.
- A run stops after 30 minutes or 100 MB of output, and Ctrl+C removes the container.
- Proxy settings in the user's Docker client configuration [still reach the container](https://docs.docker.com/engine/cli/proxy/), with their passwords if they contain any.
- The report names the container image by digest.
- CI must not run untrusted code under [`pull_request_target`](https://docs.github.com/en/actions/reference/security/secure-use). The publishing job must treat [artifacts](https://docs.github.com/en/actions/reference/security/secure-use) and [caches](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) from the test job as untrusted.
- Remaining limit: with network, compromised code can still reach other machines on the user's local network, and services on the user's own machine that accept network connections (our inference), and use the connection for attacks.
- Remaining limit: tests that load files over HTTP can read the live published copy, not the suite revision that the report names.
- Remaining risk: the implementation runs in the same process as its tests, so compromised code can forge its results. A sandbox protects the machine and the tokens, not the truth of the report. Checking results outside the sandbox is a separate decision.
- Remaining risk: a flaw in the shared kernel or the container runtime can break the isolation.
