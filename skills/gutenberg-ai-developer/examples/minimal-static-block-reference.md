# Minimal static block reference (illustrative)

This example shows the shape of a simple static block. Prefer the official create-block scaffolder for a real plugin; adapt the package/build setup and API version to the target site.

## block.json

```json
{
  "apiVersion": 3,
  "name": "acme/notice-card",
  "title": "Notice Card",
  "category": "widgets",
  "textdomain": "acme",
  "attributes": {
    "title": { "type": "string", "default": "Notice" },
    "body": { "type": "string", "default": "" }
  },
  "supports": { "html": false, "align": [ "wide" ] },
  "editorScript": "file:./index.js",
  "style": "file:./style-index.css",
  "editorStyle": "file:./index.css"
}
```

## edit.js

```jsx
import { __ } from '@wordpress/i18n';
import { useBlockProps, RichText } from '@wordpress/block-editor';

export default function Edit( { attributes, setAttributes } ) {
  const blockProps = useBlockProps( { className: 'notice-card' } );

  return (
    <section { ...blockProps }>
      <RichText
        tagName="h3"
        value={ attributes.title }
        onChange={ ( title ) => setAttributes( { title } ) }
        placeholder={ __( 'Add a title…', 'acme' ) }
        allowedFormats={ [] }
      />
      <RichText
        tagName="p"
        value={ attributes.body }
        onChange={ ( body ) => setAttributes( { body } ) }
        placeholder={ __( 'Add notice text…', 'acme' ) }
      />
    </section>
  );
}
```

## save.js

```jsx
import { useBlockProps, RichText } from '@wordpress/block-editor';

export default function save( { attributes } ) {
  return (
    <section { ...useBlockProps.save( { className: 'notice-card' } ) }>
      <RichText.Content tagName="h3" value={ attributes.title } />
      <RichText.Content tagName="p" value={ attributes.body } />
    </section>
  );
}
```

Before using this sample, verify the API version against the project's WordPress minimum, add the actual `index.js` registration entry, confirm the generated bundle names and dependencies, style it, and test save/reload/frontend output. This sample is intentionally small and is not a complete distributable plugin.
