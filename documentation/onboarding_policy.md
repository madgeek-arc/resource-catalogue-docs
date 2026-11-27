# Onboarding Policy

Each node chooses how resources of every type are onboarded. The choice is made per resource type in
`onboarding.yml` and applies to all Organisations of the node.

## Table of Contents

1. [Policies](#policies)
2. [Configuration](#configuration)
3. [Resource types](#resource-types)
4. [The shared template](#the-shared-template)
5. [What is always required](#what-is-always-required)
6. [Changing a policy](#changing-a-policy)
7. [Emails](#emails)
8. [Resource Catalogue UI](#resource-catalogue-ui)
9. [Examples](#examples)

---

## Policies

| Policy         | Behaviour                                                                                                                       |
|----------------|---------------------------------------------------------------------------------------------------------------------------------|
| `review-all`   | Every resource goes `pending` and is reviewed before it is approved.                                                            |
| `review-first` | The Organisation's first resource is its *template* and goes `pending`. Once it is approved, later resources are approved immediately. |
| `review-none`  | Every resource is approved immediately, without a review.                                                                       |

A resource that is `rejected` and then updated goes back to `pending` under `review-all`. Under `review-first` this
happens only if the Organisation's template was the one rejected. Under `review-none` resources are never rejected.

## Configuration

The policies are read from `catalogue.onboarding.policy.<type>`. The file is optional: without it the bundled defaults
([`onboarding.yml`](https://github.com/madgeek-arc/resource-catalogue/blob/master/resource-catalogue-service/src/main/resources/onboarding.yml))
apply. They are the values of the block below: `service`, `datasource`, `training_resource` and
`deployable_application` are `review-first`, `adapter` is `review-none` and `interoperability_record` is
`review-all`.

```yaml
catalogue:
  onboarding:
    policy:
      service: review-first
      datasource: review-first
      training_resource: review-first
      deployable_application: review-first
      adapter: review-none
      interoperability_record: review-all
```

Ways to provide it:

- Add the file to the Spring configuration:
  `--spring.config.additional-location=file:/path/to/application.properties,file:/path/to/onboarding.yml`
- Override a single value with a command-line argument or environment variable:
  `--catalogue.onboarding.policy.service=review-none` or `CATALOGUE_ONBOARDING_POLICY_SERVICE=review-none`
- Docker Compose: edit `compose/config/onboarding.yaml` (start from `onboarding.yaml.example`) in the
  resource-catalogue repository.

Validation at startup (the application refuses to start otherwise):

- every configurable type must be set;
- `organisation` and `catalogue` keys are rejected, their onboarding always requires approval;
- unknown keys are rejected.

The active policies are exposed to clients through `GET /config` as `onboardingPolicy`, a map of resource type to
policy (`review-all`, `review-first` or `review-none`).

## Resource types

| Key                       | Resource                   |
|---------------------------|----------------------------|
| `service`                 | Service                    |
| `datasource`              | Datasource                 |
| `training_resource`       | Training Resource          |
| `deployable_application`  | Deployable Application     |
| `adapter`                 | Adapter                    |
| `interoperability_record` | Interoperability Record (Guideline) |

A resource that belongs to a Catalogue follows its Catalogue's approval, except under `review-all`.

## The shared template

An Organisation has a single template status (`no template status`, `pending template`, `approved template`,
`rejected template`). All types set to `review-first` share it:

- the first resource of **any** of these types becomes the template;
- none of these types can be added while the template is pending;
- approving the template opens all of them.

Example: with `service` and `adapter` both `review-first`, a pending first service also blocks adding an adapter.
Types set to `review-all` or `review-none` are not affected by the template. If no type is `review-first`,
Organisations simply keep `no template status`.

A template under review cannot be deleted.

## What is always required

Under every policy, the resource's Organisation (and its Catalogue, if any) must be `approved` before a resource can be
added. Otherwise the request is refused with `403 Forbidden` and an explanatory message.

## Changing a policy

- A change affects only resources onboarded afterwards. Resources already `pending` stay `pending` until an onboarding team member verifies them.
- If a type stops being `review-first` while its template is pending, verifying that template still settles the
  Organisation's template status, so other `review-first` types are not blocked.
- A type that becomes `review-first` starts from `no template status`: the next resource of the Organisation becomes its template.

## Emails

| Policy         | Emails                                                                                                  |
|----------------|---------------------------------------------------------------------------------------------------------|
| `review-all`   | Resource-based onboarding emails to the Organisation's admins and the portal admins, for every resource. |
| `review-first` | Only the template is mailed, including its approval. Resources added after approval send nothing.       |
| `review-none`  | No onboarding emails.                                                                                   |

## Resource Catalogue UI

The UI reads `onboardingPolicy` from `GET /config` and adapts:

- status filters (pending, approved, rejected) are hidden on admin and provider lists of `review-none` types;
- "Select from rejected" is offered only for `review-first` types;
- the template notices and the *Add First Resource* menu appear only when at least one type is `review-first`.

## Examples

Strict node, everything reviewed:

```yaml
catalogue:
  onboarding:
    policy:
      service: review-all
      datasource: review-all
      training_resource: review-all
      deployable_application: review-all
      adapter: review-all
      interoperability_record: review-all
```

Open node, nothing reviewed once the Organisation is approved:

```yaml
catalogue:
  onboarding:
    policy:
      service: review-none
      datasource: review-none
      training_resource: review-none
      deployable_application: review-none
      adapter: review-none
      interoperability_record: review-none
```

Mixed node:

```yaml
catalogue:
  onboarding:
    policy:
      service: review-first
      datasource: review-first
      training_resource: review-none
      deployable_application: review-none
      adapter: review-none
      interoperability_record: review-all
```
