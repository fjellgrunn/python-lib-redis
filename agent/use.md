# Redis in Python · fjell-lib-redis 0.1.0

A shared, expiring copy needs atomic changes at one key and a clear rule for what happens to its lifetime.

## Check the fit

A single-process lookup with no shared expiry can use an in-memory cache. Child searches need a store that supports them.

Require the supported scripting and TTL behavior. A TTL is no permission check. This adapter does not supply cross-key transactions or child enumeration.

## Locate the implementation

In a wheel use the package's guides directory. In a source checkout start at the repository root. Verify the distribution with importlib.metadata before importing application code. The expected entry in the distributed project is `fjell_lib_redis/guides/AGENTS.md`. If an older artifact has no guide, compare the version and revision with the [reference checkout](https://github.com/fjellgrunn/python-lib-redis/tree/749df86d9af0ac472f5f257607134589e9bbd438). Use the matching guide as an external reference.

Use a checked source revision and its lockfile. A version label alone does not establish registry availability.

## Start with the public surface

`RedisStore`

Use a disposable client configured as in the store fixture. Check the result of a conditional change as well as the server TTL. A new client reading the winner is an independent check.

Find the relevant definitions in [the source map](api.md). Inspect [the source example or test](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py) for concrete argument shapes. Confirm imports with the package's own exports. Avoid paths inside an implementation just because an example can reach them from its source checkout.

## Ask for a bounded change

Use an isolated Redis instance. Set an expiry, replace the value conditionally and observe both its contents and remaining lifetime.

Keep application policy separate from what a library demonstrates. Only the intended value changes. The key is still expiring. A subsequent miss can be reconciled from the designated authority. Confirm the counterexample in [the verification guide](verify.md) before enabling the change.

## Give the agent a starting point

In a project-aware coding tool such as Claude Code, point to the exact installed directory. In ChatGPT, share the contract file, public declarations or cited test, and a small synthetic input. Omit customer data and credentials. Without a runner, ask for a test and label its result as predicted.

> Read the installed fjell-lib-redis manifest and FJELL_AGENT.json or the attached copies. State the revision and one reason to skip this dependency. Use an isolated Redis instance. Set an expiry, replace the value conditionally and observe both its contents and remaining lifetime. First propose a failing check. Race two creates or replay a stale remove. Check one winner and no unintended deletion. Expire the copy and verify that the authority still holds the Item. Use only synthetic data. Ask before any external write or new service. Separate predictions from tests you actually ran. Show the TTL category before and after, conflict outcome and fallback count using only synthetic data.

[Read the machine contract](../FJELL_AGENT.json) · [Open the workflow](SKILL.md)
