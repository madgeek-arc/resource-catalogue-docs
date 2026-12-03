# Configuration Template Form Builder

A **Configuration Template** describes the settings a resource needs in order to follow an Interoperability Guideline
(for example the base URL and protocol of a data source). You design the template as a form with the **form builder**.
Afterwards, every resource that follows the guideline fills in that form, producing a **Configuration Template
Instance**.

This guide explains how to create, edit and delete configuration templates, and how the resulting form is filled in.

## Table of Contents

1. [Before you start](#before-you-start)
2. [Open the templates of a guideline](#open-the-templates-of-a-guideline)
3. [Create a template](#create-a-template)
4. [The builder at a glance](#the-builder-at-a-glance)
5. [General settings](#general-settings)
6. [Subsections](#subsections)
7. [Fields](#fields)
8. [Field settings](#field-settings)
9. [Field names](#field-names)
10. [Preview and save](#preview-and-save)
11. [Edit or delete a template](#edit-or-delete-a-template)
12. [Fill in a template for a resource](#fill-in-a-template-for-a-resource)
13. [Troubleshooting](#troubleshooting)

---

## Before you start

- You need access to the Interoperability Guideline the template belongs to (you see it in your **Guidelines** list).
- The guideline must be **approved**. While it is pending, the *Manage Configuration Templates* button is disabled.
- A template belongs to exactly one guideline.

## Open the templates of a guideline

1. In **My Providers**, select the name of your provider to open its dashboard.

   ![My Providers](images/configuration_templates/01-my-providers.png)

2. In the left menu, open **Resources** and select **Guidelines**.

   ![Resources > Guidelines in the left menu](images/configuration_templates/02-sidebar-guidelines.png)

3. Find the guideline and select **Manage Configuration Templates**.

   ![Guidelines list with the Manage Configuration Templates button](images/configuration_templates/03-manage-button.png)

The **Configuration Templates Management** page lists the templates of the guideline. For each template you see its
name and description, how many resources already filled it in (**Instances**), and the **Edit** and **Delete**
actions. A guideline without templates shows *No configuration templates found*.

![Configuration Templates Management page, no templates yet](images/configuration_templates/04-management-page-empty.png)

## Create a template

1. On the management page, select **Create new**.
2. Read the note at the top of the page. The builder opens in a full-screen view.
3. Set the title and description, add your fields, and select **Save**.

The next sections describe each step.

## The builder at a glance

![The form builder: subsections on the left, fields in the centre, settings on the right](images/configuration_templates/06-builder-overview.png)

| Area                       | What it does                                                                                                         |
|----------------------------|----------------------------------------------------------------------------------------------------------------------|
| **Header bar**             | **Back** leaves the builder. **Preview** shows the form as users will see it. **Model json** shows the JSON of the form and lets you download it. **Save** stores the template. |
| **Title bar**              | Shows the title, whether the form is *Active*, and a count of sections, subsections and fields. **General settings** opens the title and description. |
| **Section tab**            | A template has a single section. You cannot add or remove sections.                                                  |
| **Subsections** (left)     | Groups of fields. Select a subsection to edit it, add a new one with **Add subsection**, or delete one with the bin icon. |
| **Content** (centre)       | The fields of the selected subsection, in the order users will see them.                                             |
| **Settings** (right)       | Settings of whatever is selected: the form, a subsection, or a field.                                                |

## General settings

Select **General settings** in the title bar. The **Main info settings** panel opens on the right and the title and
description fields appear in the centre.

![General settings](images/configuration_templates/05-general-settings.png)

| Setting         | Notes                                                                                                                  |
|-----------------|------------------------------------------------------------------------------------------------------------------------|
| **Title** \*    | Required. It is the name shown in the list of templates.                                                               |
| **Description** \*| Required. A short text explaining what the template is for.                                                          |

Under **Advanced** there is also a *Model id* input and the *Locked* and *Active* checkboxes. Leave them as they are:
the model id is always generated by the catalogue and any value you type is ignored.

## Subsections

Fields live inside subsections, which group related fields on the form (for example *Connection* and *Options*).

1. Select **Add subsection** in the left column.
2. Fill in the **Subsection name** \* and **Description** \* in the settings panel.

<!-- TODO screenshot: subsection settings (images/configuration_templates/subsection-settings.png) -->

Fields are added inside subsections, so create at least one before adding fields.

## Fields

1. Select a subsection.
2. Select **Add field** at the bottom of its content.
3. Choose the type of field in the **Create New Field** list.

<!-- TODO screenshot: field type list (images/configuration_templates/field-types.png) -->

| Group    | Type                | Use it for                                                              |
|----------|---------------------|-------------------------------------------------------------------------|
| Text     | **Simple input**    | A short single-line text.                                               |
|          | **Text area**       | A longer plain text.                                                    |
|          | **Rich text**       | Text with formatting.                                                   |
|          | **Url**             | A web address. It is checked to be a valid URL.                         |
|          | **Email**           | An email address.                                                       |
|          | **Phone number**    | A phone number.                                                         |
| Choices  | **Check box**       | One or more options that can be ticked together.                        |
|          | **Radio**           | Exactly one option out of a list.                                       |
|          | **Select**          | One option out of a drop-down list.                                     |
| Number   | **Number input**    | A number.                                                               |
| Date     | **Date input**      | A date.                                                                 |
| Group    | **Group**           | A set of related fields entered together. You can add fields inside it. |

On every field card you can:

- tick **Require this field** so that users must fill it in;
- tick **Allow multiplicity** so that users can enter several values (not available for *Radio*);
- copy the field with the **duplicate** icon, or remove it with the **bin** icon;
- change its position with the **up** and **down** arrows.

The first screenshot of [The builder at a glance](#the-builder-at-a-glance) shows a subsection with two fields.

### Options of Radio, Select and Check box fields

Type the text of the option in the **Set the label** input and select **Add option**. Use the arrows next to an
option to move it, and the minus sign to remove it.

![Options of a Check box field](images/configuration_templates/09-options-preview-model-json.png)

### Groups

A **Group** field holds other fields, which are then filled in together. Select **Add Field** inside the group to add
its fields. With **Allow multiplicity** on the group, users can add several entries, each containing all the group's
fields (for example several service checks, each with a type and a URL).

<!-- TODO screenshot: a Group field with its fields (images/configuration_templates/group-field.png) -->

## Field settings

Select a field to open its settings on the right. The panel is split into collapsible parts: **Type & behaviour**,
**Label**, **Description**, **Suggestion** and **Advanced**.

In the example below, the **Description** text appears under the field label, and the **Suggestion** appears, in
italics, under the input.

![Description and Suggestion of a field](images/configuration_templates/07-description-suggestion.png)

| Section                | Setting                                    | What it does                                                                 |
|------------------------|--------------------------------------------|------------------------------------------------------------------------------|
| **Type & behaviour**   | Field type                                 | Changes the type of the field.                                               |
|                        | Placeholder                                | Hint text inside an empty input (not for choices).                           |
|                        | Mandatory                                  | Users must fill the field in.                                                |
|                        | Allow multiplicity                         | Users can enter several values.                                              |
| **Label**              | Text                                       | The name users see above the field.                                          |
|                        | CSS classes / Styles                       | Optional appearance tweaks.                                                  |
| **Description**        | Text                                       | Help text shown under the label. **Show less** collapses long texts.         |
| **Suggestion**         | Text                                       | A short suggestion shown to users.                                           |
| **Advanced**           | This field depends on another field        | Shows the field only when another field has a given value. See below.        |
|                        | Show border                                | For groups: draws a border around them.                                      |
|                        | Hide field                                 | Keeps the field out of the form.                                             |
|                        | JSON model field name                      | The name under which the value is stored. See [Field names](#field-names).   |

### Show a field only in some cases

Use this when a field only makes sense for certain answers, for example a *Repository URL* only when the type is
*repository*.

1. Select the dependent field and open **Advanced**.
2. Tick **This field depends on another field** and choose the field it depends on.
3. Choose **Enable field for any value** (shown as soon as the other field has any value), or **Enable field for
   specific value(s)** and add each value that should show the field.

<!-- TODO screenshot: depends on another field (images/configuration_templates/depends-on.png) -->

## Field names

Every field has a **name** under which its value is stored. You rarely need to set it: when you save the template,
fields without a name get one built from their label. A label *Base URL* becomes `baseURL`, and *Classification
Field 1* becomes `classificationField1`.

Rules:

- Names must be **unique across all subsections** of the template.
- These names are **reserved**, because the catalogue manages them itself: `id`, `resourceId`,
  `configurationTemplateId`, `nodePID`, `catalogueId` and `payload`. Do not use them for your own fields.
- Once a field has a name it keeps it, even if you later change its label. This protects data already entered by users.
  To choose a name yourself, use **JSON model field name** in the field's **Advanced** settings.

![JSON model field name in the Advanced settings](images/configuration_templates/08-json-field-name.png)

## Preview and save

- Select **Preview** to see the form exactly as users will fill it in. Nothing is stored.
- Select **Model json** to see the definition of the form as JSON. **Download** saves it as a file and **Close**
  returns to the builder.

  ![Preview, Model json and Save in the header bar](images/configuration_templates/09-options-preview-model-json.png)

  ![Model json](images/configuration_templates/10-model-json.png)

- Select **Save** to store the template. You return to the management page and the template appears in the list.

The template cannot be saved when:

- the **title** or **description** is empty (open **General settings**);
- a field name is reserved, or used more than once.

An error message at the top of the page tells you which of these applies.

<!-- TODO screenshot: save error message (images/configuration_templates/save-error.png) -->

## Edit or delete a template

On the management page, use **Edit** to reopen a template in the builder, or **Delete** to remove it. Deleting asks
you to confirm.

![Edit and Delete actions](images/configuration_templates/11-management-page.png)

**A template that has instances cannot be edited or deleted.** The **Instances** column shows how many resources
filled it in, and the **Edit** and **Delete** buttons are greyed out. This protects the data that resources have
already entered. To change such a template, first delete its instances (see below), or create a new template.

![A template with one instance: Edit and Delete are disabled](images/configuration_templates/17-template-with-instances.png)

## Fill in a template for a resource

Resources that follow the guideline see each configuration template of the guideline as a form.

1. Open the dashboard of the resource (for example, in the provider dashboard open **Resources** > **Services** and
   select the service).

   ![Provider dashboard, Services list](images/configuration_templates/12-resources-services.png)

2. If the guideline is not yet assigned to the resource, select **Add/Remove Guidelines** in the left menu.

   ![Add/Remove Guidelines in the left menu](images/configuration_templates/13-sidebar-add-remove-guidelines.png)

3. Pick the guideline from the list (only approved guidelines are listed) and select **Submit**.

   ![Selecting the guideline](images/configuration_templates/14-select-guideline.png)

4. The guideline now appears under **GUIDELINES** in the left menu. Select it to open the forms of its configuration
   templates, one form per template.

   ![The form of a configuration template](images/configuration_templates/15-instance-form.png)

5. Fill in the form. Required fields are marked with an asterisk (\*). If the template has several subsections,
   each one is a tab above the fields.
6. Select **Save**. A confirmation appears when the instance is stored.

   ![A filled in form](images/configuration_templates/16-instance-form-filled.png)

To change the values later, edit the form and **Save** again.

### Delete an instance

Once an instance is saved, a **Delete** button appears next to **Save**. After you confirm, the instance is removed and
the form shows empty again. You can then fill it in again, or leave it empty.

<!-- TODO screenshot: Delete button next to Save on a saved instance (images/configuration_templates/instance-delete.png) -->

Deleting the last instance of a template makes the template editable and deletable again.

## Troubleshooting

| Problem                                                       | Cause and solution                                                                                               |
|---------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| *Manage Configuration Templates* is disabled                  | The guideline is still pending. Wait for it to be approved.                                                      |
| **Edit** or **Delete** is disabled for a template             | Resources have filled it in. Delete those instances first.                                                       |
| Save fails with "Title is required" or "Description is required" | Open **General settings** and fill both in.                                                                   |
| Save fails with a reserved or duplicate field name            | Rename the field in **JSON model field name** under **Advanced**.                                                |
| A field does not appear on the form                           | Check that **Hide field** is off, and that its *depends on another field* condition is met.                       |
