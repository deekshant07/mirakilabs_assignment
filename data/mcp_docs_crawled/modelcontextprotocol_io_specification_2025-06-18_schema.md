## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#common-types)  Common Types

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#annotations)  `Annotations`

interfaceAnnotations{

[audience](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations-audience)?: [Role](https://modelcontextprotocol.io/specification/2025-06-18/schema#role)\[\];

[lastModified](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations-lastmodified)?:string;

[priority](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations-priority)?:number;

}

Optional annotations for the client. The client can use annotations to inform how objects are used or displayed

`Optional` audience

audience?: [Role](https://modelcontextprotocol.io/specification/2025-06-18/schema#role)\[\]

Describes who the intended customer of this object or data is.

It can include multiple entries to indicate content useful for multiple audiences (e.g., `[“user”, “assistant”]`).

`Optional` lastModified

lastModified?:string

The moment the resource was last modified, as an ISO 8601 formatted string.

Should be an ISO 8601 formatted string (e.g., “2025-01-12T15:00:58Z”).

Examples: last activity timestamp in an open file, timestamp when the resource
was attached, etc.

`Optional` priority

priority?:number

Describes how important this data is for operating the server.

A value of 1 means “most important,” and indicates that the data is
effectively required, while 0 means “least important,” and indicates that
the data is entirely optional.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#audiocontent)  `AudioContent`

interfaceAudioContent{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#audiocontent-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#audiocontent-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[data](https://modelcontextprotocol.io/specification/2025-06-18/schema#audiocontent-data):string;

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#audiocontent-mimetype):string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“audio”;

}

Audio provided to or from an LLM.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

data

data:string

The base64-encoded audio data.

mimeType

mimeType:string

The MIME type of the audio. Different providers may support different audio types.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#blobresourcecontents)  `BlobResourceContents`

interfaceBlobResourceContents{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#blobresourcecontents-_meta)?:{\[key:string\]:unknown};

[blob](https://modelcontextprotocol.io/specification/2025-06-18/schema#blobresourcecontents-blob):string;

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#blobresourcecontents-mimetype)?:string;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#blobresourcecontents-uri):string;

}

The contents of a specific resource or sub-resource.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

blob

blob:string

A base64-encoded string representing the binary data of the item.

`Optional` mimeType

mimeType?:string

The MIME type of this resource, if known.

uri

uri:string

The URI of this resource.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#booleanschema)  `BooleanSchema`

interfaceBooleanSchema{

[default](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:boolean;

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“boolean”;

}

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#clientcapabilities)  `ClientCapabilities`

interfaceClientCapabilities{

[elicitation](https://modelcontextprotocol.io/specification/2025-06-18/schema#clientcapabilities-elicitation)?:object;

[experimental](https://modelcontextprotocol.io/specification/2025-06-18/schema#clientcapabilities-experimental)?:{\[key:string\]:object};

[roots](https://modelcontextprotocol.io/specification/2025-06-18/schema#clientcapabilities-roots)?:{listChanged?:boolean};

[sampling](https://modelcontextprotocol.io/specification/2025-06-18/schema#clientcapabilities-sampling)?:object;

}

Capabilities a client may support. Known capabilities are defined here, in this schema, but this is not a closed set: any client can define its own, additional capabilities.

`Optional` elicitation

elicitation?:object

Present if the client supports elicitation from the server.

`Optional` experimental

experimental?:{\[key:string\]:object}

Experimental, non-standard capabilities that the client supports.

`Optional` roots

roots?:{listChanged?:boolean}

Present if the client supports listing roots.

Type declaration

- `Optional` listChanged?: boolean

Whether the client supports notifications for changes to the roots list.

`Optional` sampling

sampling?:object

Present if the client supports sampling from an LLM.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#contentblock)  `ContentBlock`

ContentBlock:

\|

\|

\|

\|

\|

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#cursor)  `Cursor`

Cursor:string

An opaque token used to represent a cursor for pagination.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#embeddedresource)  `EmbeddedResource`

interfaceEmbeddedResource{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#embeddedresource-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#embeddedresource-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[resource](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [TextResourceContents](https://modelcontextprotocol.io/specification/2025-06-18/schema#textresourcecontents) \| [BlobResourceContents](https://modelcontextprotocol.io/specification/2025-06-18/schema#blobresourcecontents);

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resource”;

}

The contents of a resource, embedded into a prompt or tool call result.

It is up to the client how best to render embedded resources for the benefit
of the LLM and/or the user.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#emptyresult)  `EmptyResult`

EmptyResult:

A response that indicates success but carries no data.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#enumschema)  `EnumSchema`

interfaceEnumSchema{

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[enum](https://modelcontextprotocol.io/specification/2025-06-18/schema#):string\[\];

[enumNames](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string\[\];

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“string”;

}

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#imagecontent)  `ImageContent`

interfaceImageContent{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#imagecontent-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#imagecontent-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[data](https://modelcontextprotocol.io/specification/2025-06-18/schema#imagecontent-data):string;

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#imagecontent-mimetype):string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“image”;

}

An image provided to or from an LLM.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

data

data:string

The base64-encoded image data.

mimeType

mimeType:string

The MIME type of the image. Different providers may support different image types.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#implementation)  `Implementation`

interfaceImplementation{

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#implementation-name):string;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#implementation-title)?:string;

[version](https://modelcontextprotocol.io/specification/2025-06-18/schema#):string;

}

Describes the name and version of an MCP implementation, with an optional title for UI representation.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#jsonrpcerror)  `JSONRPCError`

interfaceJSONRPCError{

[error](https://modelcontextprotocol.io/specification/2025-06-18/schema#jsonrpcerror-error):{code:number;data?:unknown;message:string};

[id](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [RequestId](https://modelcontextprotocol.io/specification/2025-06-18/schema#requestid);

[jsonrpc](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“2.0”;

}

A response to a request that indicates an error occurred.

error

error:{code:number;data?:unknown;message:string}

Type declaration

- code: number

The error type that occurred.

- `Optional` data?: unknown

Additional information about the error. The value of this member is defined by the sender (e.g. detailed error information, nested errors etc.).

- message: string

A short description of the error. The message SHOULD be limited to a concise single sentence.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#jsonrpcnotification)  `JSONRPCNotification`

interfaceJSONRPCNotification{

[jsonrpc](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“2.0”;

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):string;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#jsonrpcnotification-params)?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown};

}

A notification which does not expect a response.

`Optional` params

params?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#jsonrpcrequest)  `JSONRPCRequest`

interfaceJSONRPCRequest{

[id](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [RequestId](https://modelcontextprotocol.io/specification/2025-06-18/schema#requestid);

[jsonrpc](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“2.0”;

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):string;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#jsonrpcrequest-params)?:{

\_meta?:{progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown};

\[key:string\]:unknown;

};

}

A request that expects a response.

`Optional` params

params?:{

\_meta?:{progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown};

\[key:string\]:unknown;

}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

  - `Optional` progressToken?:

    If specified, the caller is requesting out-of-band progress notifications for this request (as represented by notifications/progress). The value of this parameter is an opaque token that will be attached to any subsequent notifications. The receiver is not obligated to provide these notifications.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#jsonrpcresponse)  `JSONRPCResponse`

interfaceJSONRPCResponse{

[id](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [RequestId](https://modelcontextprotocol.io/specification/2025-06-18/schema#requestid);

[jsonrpc](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“2.0”;

[result](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Result](https://modelcontextprotocol.io/specification/2025-06-18/schema#result);

}

A successful (non-error) response to a request.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#logginglevel)  `LoggingLevel`

LoggingLevel:

\|“debug”

\|“info”

\|“notice”

\|“warning”

\|“error”

\|“critical”

\|“alert”

\|“emergency”

The severity of a log message.

These map to syslog message severities, as specified in RFC-5424: [https://datatracker.ietf.org/doc/html/rfc5424#section-6.2.1](https://datatracker.ietf.org/doc/html/rfc5424#section-6.2.1)

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#modelhint)  `ModelHint`

interfaceModelHint{

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelhint-name)?:string;

}

Hints to use for model selection.

Keys not declared here are currently left unspecified by the spec and are up
to the client to interpret.

`Optional` name

name?:string

A hint for a model name.

The client SHOULD treat this as a substring of a model name; for example:

- `claude-3-5-sonnet` should match `claude-3-5-sonnet-20241022`
- `sonnet` should match `claude-3-5-sonnet-20241022`, `claude-3-sonnet-20240229`, etc.
- `claude` should match any Claude model

The client MAY also map the string to a different provider’s model name or a different model family, as long as it fills a similar niche; for example:

- `gemini-1.5-flash` could match `claude-3-haiku-20240307`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#modelpreferences)  `ModelPreferences`

interfaceModelPreferences{

[costPriority](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelpreferences-costpriority)?:number;

[hints](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelpreferences-hints)?: [ModelHint](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelhint)\[\];

[intelligencePriority](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelpreferences-intelligencepriority)?:number;

[speedPriority](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelpreferences-speedpriority)?:number;

}

The server’s preferences for model selection, requested of the client during sampling.

Because LLMs can vary along multiple dimensions, choosing the “best” model is
rarely straightforward. Different models excel in different areas—some are
faster but less capable, others are more capable but more expensive, and so
on. This interface allows servers to express their priorities across multiple
dimensions to help clients make an appropriate selection for their use case.

These preferences are always advisory. The client MAY ignore them. It is also
up to the client to decide how to interpret these preferences and how to
balance them against other considerations.

`Optional` costPriority

costPriority?:number

How much to prioritize cost when selecting a model. A value of 0 means cost
is not important, while a value of 1 means cost is the most important
factor.

`Optional` hints

hints?: [ModelHint](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelhint)\[\]

Optional hints to use for model selection.

If multiple hints are specified, the client MUST evaluate them in order
(such that the first match is taken).

The client SHOULD prioritize these hints over the numeric priorities, but
MAY still use the priorities to select from ambiguous matches.

`Optional` intelligencePriority

intelligencePriority?:number

How much to prioritize intelligence and capabilities when selecting a
model. A value of 0 means intelligence is not important, while a value of 1
means intelligence is the most important factor.

`Optional` speedPriority

speedPriority?:number

How much to prioritize sampling speed (latency) when selecting a model. A
value of 0 means speed is not important, while a value of 1 means speed is
the most important factor.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#numberschema)  `NumberSchema`

interfaceNumberSchema{

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[maximum](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:number;

[minimum](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:number;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“number”\|“integer”;

}

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#primitiveschemadefinition)  `PrimitiveSchemaDefinition`

PrimitiveSchemaDefinition:

\|

\|

\|

\|

Restricted schema definitions that only allow primitive types
without nested objects or arrays.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#progresstoken)  `ProgressToken`

ProgressToken:string\|number

A progress token, used to associate progress notifications with the original request.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#prompt)  `Prompt`

interfacePrompt{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#prompt-_meta)?:{\[key:string\]:unknown};

[arguments](https://modelcontextprotocol.io/specification/2025-06-18/schema#prompt-arguments)?: [PromptArgument](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptargument)\[\];

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#prompt-description)?:string;

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#prompt-name):string;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#prompt-title)?:string;

}

A prompt or prompt template that the server offers.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` arguments

arguments?: [PromptArgument](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptargument)\[\]

A list of arguments to use for templating the prompt.

`Optional` description

description?:string

An optional description of what this prompt provides

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#promptargument)  `PromptArgument`

interfacePromptArgument{

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptargument-description)?:string;

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptargument-name):string;

[required](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptargument-required)?:boolean;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptargument-title)?:string;

}

Describes an argument that a prompt can accept.

`Optional` description

description?:string

A human-readable description of the argument.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` required

required?:boolean

Whether this argument must be provided.

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#promptmessage)  `PromptMessage`

interfacePromptMessage{

[content](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [ContentBlock](https://modelcontextprotocol.io/specification/2025-06-18/schema#contentblock);

[role](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Role](https://modelcontextprotocol.io/specification/2025-06-18/schema#role);

}

Describes a message returned as part of a prompt.

This is similar to `SamplingMessage`, but also supports the embedding of
resources from the MCP server.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#promptreference)  `PromptReference`

interfacePromptReference{

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptreference-name):string;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptreference-title)?:string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“ref/prompt”;

}

Identifies a prompt.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#requestid)  `RequestId`

RequestId:string\|number

A uniquely identifying ID for a request in JSON-RPC.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resource)  `Resource`

interfaceResource{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-description)?:string;

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-mimetype)?:string;

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-name):string;

[size](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-size)?:number;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-title)?:string;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource-uri):string;

}

A known resource that the server is capable of reading.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

`Optional` description

description?:string

A description of what this resource represents.

This can be used by clients to improve the LLM’s understanding of available resources. It can be thought of like a “hint” to the model.

`Optional` mimeType

mimeType?:string

The MIME type of this resource, if known.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` size

size?:number

The size of the raw resource content, in bytes (i.e., before base64 encoding or any tokenization), if known.

This can be used by Hosts to display file sizes and estimate context window usage.

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

uri

uri:string

The URI of this resource.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resourcecontents)  `ResourceContents`

interfaceResourceContents{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcecontents-_meta)?:{\[key:string\]:unknown};

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcecontents-mimetype)?:string;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcecontents-uri):string;

}

The contents of a specific resource or sub-resource.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` mimeType

mimeType?:string

The MIME type of this resource, if known.

uri

uri:string

The URI of this resource.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resourcelink)  `ResourceLink`

interfaceResourceLink{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-description)?:string;

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-mimetype)?:string;

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-name):string;

[size](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-size)?:number;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-title)?:string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resource\_link”;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelink-uri):string;

}

A resource that the server is capable of reading, included in a prompt or tool call result.

Note: resource links returned by tools are not guaranteed to appear in the results of `resources/list` requests.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

`Optional` description

description?:string

A description of what this resource represents.

This can be used by clients to improve the LLM’s understanding of available resources. It can be thought of like a “hint” to the model.

`Optional` mimeType

mimeType?:string

The MIME type of this resource, if known.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` size

size?:number

The size of the raw resource content, in bytes (i.e., before base64 encoding or any tokenization), if known.

This can be used by Hosts to display file sizes and estimate context window usage.

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

uri

uri:string

The URI of this resource.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resourcetemplate)  `ResourceTemplate`

interfaceResourceTemplate{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-description)?:string;

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-mimetype)?:string;

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-name):string;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-title)?:string;

[uriTemplate](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate-uritemplate):string;

}

A template description for resources available on the server.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

`Optional` description

description?:string

A description of what this template is for.

This can be used by clients to improve the LLM’s understanding of available resources. It can be thought of like a “hint” to the model.

`Optional` mimeType

mimeType?:string

The MIME type for all resources that match this template. This should only be included if all resources matching this template have the same type.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

uriTemplate

uriTemplate:string

A URI template (according to RFC 6570) that can be used to construct resource URIs.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resourcetemplatereference)  `ResourceTemplateReference`

interfaceResourceTemplateReference{

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“ref/resource”;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplatereference-uri):string;

}

A reference to a resource or resource template definition.

uri

uri:string

The URI or URI template of the resource.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#result)  `Result`

interfaceResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#result-_meta)?:{\[key:string\]:unknown};

\[key:string\]:unknown;

}

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#role)  `Role`

Role:“user”\|“assistant”

The sender or recipient of messages and data in a conversation.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#root)  `Root`

interfaceRoot{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#root-_meta)?:{\[key:string\]:unknown};

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#root-name)?:string;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#root-uri):string;

}

Represents a root directory or file that the server can operate on.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` name

name?:string

An optional name for the root. This can be used to provide a human-readable
identifier for the root, which may be useful for display purposes or for
referencing the root in other parts of the application.

uri

uri:string

The URI identifying the root. This _must_ start with file:// for now.
This restriction may be relaxed in future versions of the protocol to allow
other URI schemes.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#samplingmessage)  `SamplingMessage`

interfaceSamplingMessage{

[content](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [TextContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#textcontent) \| [ImageContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#imagecontent) \| [AudioContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#audiocontent);

[role](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Role](https://modelcontextprotocol.io/specification/2025-06-18/schema#role);

}

Describes a message issued to or received from an LLM API.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#servercapabilities)  `ServerCapabilities`

interfaceServerCapabilities{

[completions](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities-completions)?:object;

[experimental](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities-experimental)?:{\[key:string\]:object};

[logging](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities-logging)?:object;

[prompts](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities-prompts)?:{listChanged?:boolean};

[resources](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities-resources)?:{listChanged?:boolean;subscribe?:boolean};

[tools](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities-tools)?:{listChanged?:boolean};

}

Capabilities that a server may support. Known capabilities are defined here, in this schema, but this is not a closed set: any server can define its own, additional capabilities.

`Optional` completions

completions?:object

Present if the server supports argument autocompletion suggestions.

`Optional` experimental

experimental?:{\[key:string\]:object}

Experimental, non-standard capabilities that the server supports.

`Optional` logging

logging?:object

Present if the server supports sending log messages to the client.

`Optional` prompts

prompts?:{listChanged?:boolean}

Present if the server offers any prompt templates.

Type declaration

- `Optional` listChanged?: boolean

Whether this server supports notifications for changes to the prompt list.

`Optional` resources

resources?:{listChanged?:boolean;subscribe?:boolean}

Present if the server offers any resources to read.

Type declaration

- `Optional` listChanged?: boolean

Whether this server supports notifications for changes to the resource list.

- `Optional` subscribe?: boolean

Whether this server supports subscribing to resource updates.

`Optional` tools

tools?:{listChanged?:boolean}

Present if the server offers any tools to call.

Type declaration

- `Optional` listChanged?: boolean

Whether this server supports notifications for changes to the tool list.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#stringschema)  `StringSchema`

interfaceStringSchema{

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[format](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:“uri”\|“email”\|“date”\|“date-time”;

[maxLength](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:number;

[minLength](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:number;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#)?:string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“string”;

}

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#textcontent)  `TextContent`

interfaceTextContent{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#textcontent-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#textcontent-annotations)?: [Annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#annotations);

[text](https://modelcontextprotocol.io/specification/2025-06-18/schema#textcontent-text):string;

[type](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“text”;

}

Text provided to or from an LLM.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional annotations for the client.

text

text:string

The text content of the message.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#textresourcecontents)  `TextResourceContents`

interfaceTextResourceContents{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#textresourcecontents-_meta)?:{\[key:string\]:unknown};

[mimeType](https://modelcontextprotocol.io/specification/2025-06-18/schema#textresourcecontents-mimetype)?:string;

[text](https://modelcontextprotocol.io/specification/2025-06-18/schema#textresourcecontents-text):string;

[uri](https://modelcontextprotocol.io/specification/2025-06-18/schema#textresourcecontents-uri):string;

}

The contents of a specific resource or sub-resource.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` mimeType

mimeType?:string

The MIME type of this resource, if known.

text

text:string

The text of the item. This must only be set if the item can actually be represented as text (not binary data).

uri

uri:string

The URI of this resource.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#tool)  `Tool`

interfaceTool{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-_meta)?:{\[key:string\]:unknown};

[annotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-annotations)?: [ToolAnnotations](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations);

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-description)?:string;

[inputSchema](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-inputschema):{

properties?:{\[key:string\]:object};

required?:string\[\];

type:“object”;

};

[name](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-name):string;

[outputSchema](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-outputschema)?:{

properties?:{\[key:string\]:object};

required?:string\[\];

type:“object”;

};

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool-title)?:string;

}

Definition for a tool the client can call.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` annotations

annotations?:

Optional additional tool information.

Display name precedence order is: title, annotations.title, then name.

`Optional` description

description?:string

A human-readable description of the tool.

This can be used by clients to improve the LLM’s understanding of available tools. It can be thought of like a “hint” to the model.

inputSchema

inputSchema:{

properties?:{\[key:string\]:object};

required?:string\[\];

type:“object”;

}

A JSON Schema object defining the expected parameters for the tool.

name

name:string

Intended for programmatic or logical use, but used as a display name in past specs or fallback (if title isn’t present).

`Optional` outputSchema

outputSchema?:{

properties?:{\[key:string\]:object};

required?:string\[\];

type:“object”;

}

An optional JSON Schema object defining the structure of the tool’s output returned in
the structuredContent field of a CallToolResult.

`Optional` title

title?:string

Intended for UI and end-user contexts — optimized to be human-readable and easily understood,
even by those unfamiliar with domain-specific terminology.

If not provided, the name should be used for display (except for Tool,
where `annotations.title` should be given precedence over using `name`,
if present).

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#toolannotations)  `ToolAnnotations`

interfaceToolAnnotations{

[destructiveHint](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations-destructivehint)?:boolean;

[idempotentHint](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations-idempotenthint)?:boolean;

[openWorldHint](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations-openworldhint)?:boolean;

[readOnlyHint](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations-readonlyhint)?:boolean;

[title](https://modelcontextprotocol.io/specification/2025-06-18/schema#toolannotations-title)?:string;

}

Additional properties describing a Tool to clients.

NOTE: all properties in ToolAnnotations are **hints**.
They are not guaranteed to provide a faithful description of
tool behavior (including descriptive properties like `title`).

Clients should never make tool use decisions based on ToolAnnotations
received from untrusted servers.

`Optional` destructiveHint

destructiveHint?:boolean

If true, the tool may perform destructive updates to its environment.
If false, the tool performs only additive updates.

(This property is meaningful only when `readOnlyHint == false`)

Default: true

`Optional` idempotentHint

idempotentHint?:boolean

If true, calling the tool repeatedly with the same arguments
will have no additional effect on the its environment.

(This property is meaningful only when `readOnlyHint == false`)

Default: false

`Optional` openWorldHint

openWorldHint?:boolean

If true, this tool may interact with an “open world” of external
entities. If false, the tool’s domain of interaction is closed.
For example, the world of a web search tool is open, whereas that
of a memory tool is not.

Default: true

`Optional` readOnlyHint

readOnlyHint?:boolean

If true, the tool does not modify its environment.

Default: false

`Optional` title

title?:string

A human-readable title for the tool.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#completion%2Fcomplete)  `completion/complete`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#completerequest)  `CompleteRequest`

interfaceCompleteRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“completion/complete”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#completerequest-params):{

argument:{name:string;value:string};

context?:{arguments?:{\[key:string\]:string}};

ref: [PromptReference](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptreference) \| [ResourceTemplateReference](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplatereference);

};

}

A request from the client to the server, to ask for completion options.

params

params:{

argument:{name:string;value:string};

context?:{arguments?:{\[key:string\]:string}};

ref: [PromptReference](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptreference) \| [ResourceTemplateReference](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplatereference);

}

Type declaration

- argument: {name:string;value:string}

The argument’s information

  - name: string

    The name of the argument

  - value: string

    The value of the argument to use for completion matching.
- `Optional` context?: {arguments?:{\[key:string\]:string}}

Additional, optional context for completions

  - `Optional` arguments?: {\[key:string\]:string}

    Previously-resolved variables in a URI template or prompt.
- ref:

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#completeresult)  `CompleteResult`

interfaceCompleteResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#completeresult-_meta)?:{\[key:string\]:unknown};

[completion](https://modelcontextprotocol.io/specification/2025-06-18/schema#completeresult-completion):{hasMore?:boolean;total?:number;values:string\[\]};

\[key:string\]:unknown;

}

The server’s response to a completion/complete request

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

completion

completion:{hasMore?:boolean;total?:number;values:string\[\]}

Type declaration

- `Optional` hasMore?: boolean

Indicates whether there are additional completion options beyond those provided in the current response, even if the exact total is unknown.

- `Optional` total?: number

The total number of completion options available. This can exceed the number of values actually sent in the response.

- values: string\[\]

An array of completion values. Must not exceed 100 items.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#elicitation%2Fcreate)  `elicitation/create`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#elicitrequest)  `ElicitRequest`

interfaceElicitRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“elicitation/create”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#elicitrequest-params):{

message:string;

requestedSchema:{

properties:{\[key:string\]: [PrimitiveSchemaDefinition](https://modelcontextprotocol.io/specification/2025-06-18/schema#primitiveschemadefinition)};

required?:string\[\];

type:“object”;

};

};

}

A request from the server to elicit additional information from the user via the client.

params

params:{

message:string;

requestedSchema:{

properties:{\[key:string\]: [PrimitiveSchemaDefinition](https://modelcontextprotocol.io/specification/2025-06-18/schema#primitiveschemadefinition)};

required?:string\[\];

type:“object”;

};

}

Type declaration

- message: string

The message to present to the user.

- requestedSchema: {

properties:{\[key:string\]: [PrimitiveSchemaDefinition](https://modelcontextprotocol.io/specification/2025-06-18/schema#primitiveschemadefinition)};

required?:string\[\];

type:“object”;

}

A restricted subset of JSON Schema.
Only top-level properties are allowed, without nesting.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#elicitresult)  `ElicitResult`

interfaceElicitResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#elicitresult-_meta)?:{\[key:string\]:unknown};

[action](https://modelcontextprotocol.io/specification/2025-06-18/schema#elicitresult-action):“accept”\|“decline”\|“cancel”;

[content](https://modelcontextprotocol.io/specification/2025-06-18/schema#elicitresult-content)?:{\[key:string\]:string\|number\|boolean};

\[key:string\]:unknown;

}

The client’s response to an elicitation request.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

action

action:“accept”\|“decline”\|“cancel”

The user action in response to the elicitation.

- “accept”: User submitted the form/confirmed the action
- “decline”: User explicitly declined the action
- “cancel”: User dismissed without making an explicit choice

`Optional` content

content?:{\[key:string\]:string\|number\|boolean}

The submitted form data, only present when action is “accept”.
Contains values matching the requested schema.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#initialize)  `initialize`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#initializerequest)  `InitializeRequest`

interfaceInitializeRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“initialize”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#initializerequest-params):{

capabilities: [ClientCapabilities](https://modelcontextprotocol.io/specification/2025-06-18/schema#clientcapabilities);

clientInfo: [Implementation](https://modelcontextprotocol.io/specification/2025-06-18/schema#implementation);

protocolVersion:string;

};

}

This request is sent from the client to the server when it first connects, asking it to begin initialization.

params

params:{

capabilities: [ClientCapabilities](https://modelcontextprotocol.io/specification/2025-06-18/schema#clientcapabilities);

clientInfo: [Implementation](https://modelcontextprotocol.io/specification/2025-06-18/schema#implementation);

protocolVersion:string;

}

Type declaration

- capabilities:

- clientInfo:

- protocolVersion: string

The latest version of the Model Context Protocol that the client supports. The client MAY decide to support older versions as well.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#initializeresult)  `InitializeResult`

interfaceInitializeResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#initializeresult-_meta)?:{\[key:string\]:unknown};

[capabilities](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [ServerCapabilities](https://modelcontextprotocol.io/specification/2025-06-18/schema#servercapabilities);

[instructions](https://modelcontextprotocol.io/specification/2025-06-18/schema#initializeresult-instructions)?:string;

[protocolVersion](https://modelcontextprotocol.io/specification/2025-06-18/schema#initializeresult-protocolversion):string;

[serverInfo](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Implementation](https://modelcontextprotocol.io/specification/2025-06-18/schema#implementation);

\[key:string\]:unknown;

}

After receiving an initialize request from the client, the server sends this response.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` instructions

instructions?:string

Instructions describing how to use the server and its features.

This can be used by clients to improve the LLM’s understanding of available tools, resources, etc. It can be thought of like a “hint” to the model. For example, this information MAY be added to the system prompt.

protocolVersion

protocolVersion:string

The version of the Model Context Protocol that the server wants to use. This may not match the version that the client requested. If the client cannot support this version, it MUST disconnect.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#logging%2Fsetlevel)  `logging/setLevel`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#setlevelrequest)  `SetLevelRequest`

interfaceSetLevelRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“logging/setLevel”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#setlevelrequest-params):{level: [LoggingLevel](https://modelcontextprotocol.io/specification/2025-06-18/schema#logginglevel)};

}

A request from the client to the server, to enable or adjust logging.

params

params:{level: [LoggingLevel](https://modelcontextprotocol.io/specification/2025-06-18/schema#logginglevel)}

Type declaration

- level:

The level of logging that the client wants to receive from the server. The server should send all logs at this level and higher (i.e., more severe) to the client as notifications/message.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Fcancelled)  `notifications/cancelled`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#cancellednotification)  `CancelledNotification`

interfaceCancelledNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/cancelled”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#cancellednotification-params):{reason?:string;requestId: [RequestId](https://modelcontextprotocol.io/specification/2025-06-18/schema#requestid)};

}

This notification can be sent by either side to indicate that it is cancelling a previously-issued request.

The request SHOULD still be in-flight, but due to communication latency, it is always possible that this notification MAY arrive after the request has already finished.

This notification indicates that the result will be unused, so any associated processing SHOULD cease.

A client MUST NOT attempt to cancel its `initialize` request.

params

params:{reason?:string;requestId: [RequestId](https://modelcontextprotocol.io/specification/2025-06-18/schema#requestid)}

Type declaration

- `Optional` reason?: string

An optional string describing the reason for the cancellation. This MAY be logged or presented to the user.

- requestId:

The ID of the request to cancel.

This MUST correspond to the ID of a request previously issued in the same direction.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Finitialized)  `notifications/initialized`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#initializednotification)  `InitializedNotification`

interfaceInitializedNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/initialized”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#initializednotification-params)?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown};

}

This notification is sent from the client to the server after initialization has finished.

`Optional` params

params?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Fmessage)  `notifications/message`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#loggingmessagenotification)  `LoggingMessageNotification`

interfaceLoggingMessageNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/message”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#loggingmessagenotification-params):{data:unknown;level: [LoggingLevel](https://modelcontextprotocol.io/specification/2025-06-18/schema#logginglevel);logger?:string};

}

Notification of a log message passed from server to client. If no logging/setLevel request has been sent from the client, the server MAY decide which messages to send automatically.

params

params:{data:unknown;level: [LoggingLevel](https://modelcontextprotocol.io/specification/2025-06-18/schema#logginglevel);logger?:string}

Type declaration

- data: unknown

The data to be logged, such as a string message or an object. Any JSON serializable type is allowed here.

- level:

The severity of this log message.

- `Optional` logger?: string

An optional name of the logger issuing this message.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Fprogress)  `notifications/progress`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#progressnotification)  `ProgressNotification`

interfaceProgressNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/progress”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#progressnotification-params):{

message?:string;

progress:number;

progressToken: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);

total?:number;

};

}

An out-of-band notification used to inform the receiver of a progress update for a long-running request.

params

params:{

message?:string;

progress:number;

progressToken: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);

total?:number;

}

Type declaration

- `Optional` message?: string

An optional message describing the current progress.

- progress: number

The progress thus far. This should increase every time progress is made, even if the total is unknown.

- progressToken:

The progress token which was given in the initial request, used to associate this notification with the request that is proceeding.

- `Optional` total?: number

Total number of items to process (or total progress required), if known.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Fprompts%2Flist-changed)  `notifications/prompts/list_changed`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#promptlistchangednotification)  `PromptListChangedNotification`

interfacePromptListChangedNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/prompts/list\_changed”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptlistchangednotification-params)?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown};

}

An optional notification from the server to the client, informing it that the list of prompts it offers has changed. This may be issued by servers without any previous subscription from the client.

`Optional` params

params?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Fresources%2Flist-changed)  `notifications/resources/list_changed`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resourcelistchangednotification)  `ResourceListChangedNotification`

interfaceResourceListChangedNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/resources/list\_changed”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcelistchangednotification-params)?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown};

}

An optional notification from the server to the client, informing it that the list of resources it can read from has changed. This may be issued by servers without any previous subscription from the client.

`Optional` params

params?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Fresources%2Fupdated)  `notifications/resources/updated`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resourceupdatednotification)  `ResourceUpdatedNotification`

interfaceResourceUpdatedNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/resources/updated”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourceupdatednotification-params):{uri:string};

}

A notification from the server to the client, informing it that a resource has changed and may need to be read again. This should only be sent if the client previously sent a resources/subscribe request.

params

params:{uri:string}

Type declaration

- uri: string

The URI of the resource that has been updated. This might be a sub-resource of the one that the client actually subscribed to.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Froots%2Flist-changed)  `notifications/roots/list_changed`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#rootslistchangednotification)  `RootsListChangedNotification`

interfaceRootsListChangedNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/roots/list\_changed”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#rootslistchangednotification-params)?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown};

}

A notification from the client to the server, informing it that the list of roots has changed.
This notification should be sent whenever the client adds, removes, or modifies any root.
The server should then request an updated list of roots using the ListRootsRequest.

`Optional` params

params?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#notifications%2Ftools%2Flist-changed)  `notifications/tools/list_changed`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#toollistchangednotification)  `ToolListChangedNotification`

interfaceToolListChangedNotification{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“notifications/tools/list\_changed”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#toollistchangednotification-params)?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown};

}

An optional notification from the server to the client, informing it that the list of tools it offers has changed. This may be issued by servers without any previous subscription from the client.

`Optional` params

params?:{\_meta?:{\[key:string\]:unknown};\[key:string\]:unknown}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#ping)  `ping`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#pingrequest)  `PingRequest`

interfacePingRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“ping”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#pingrequest-params)?:{

\_meta?:{progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown};

\[key:string\]:unknown;

};

}

A ping, issued by either the server or the client, to check that the other party is still alive. The receiver must promptly respond, or else may be disconnected.

`Optional` params

params?:{

\_meta?:{progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown};

\[key:string\]:unknown;

}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

  - `Optional` progressToken?:

    If specified, the caller is requesting out-of-band progress notifications for this request (as represented by notifications/progress). The value of this parameter is an opaque token that will be attached to any subsequent notifications. The receiver is not obligated to provide these notifications.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#prompts%2Fget)  `prompts/get`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#getpromptrequest)  `GetPromptRequest`

interfaceGetPromptRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“prompts/get”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#getpromptrequest-params):{arguments?:{\[key:string\]:string};name:string};

}

Used by the client to get a prompt provided by the server.

params

params:{arguments?:{\[key:string\]:string};name:string}

Type declaration

- `Optional` arguments?: {\[key:string\]:string}

Arguments to use for templating the prompt.

- name: string

The name of the prompt or prompt template.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#getpromptresult)  `GetPromptResult`

interfaceGetPromptResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#getpromptresult-_meta)?:{\[key:string\]:unknown};

[description](https://modelcontextprotocol.io/specification/2025-06-18/schema#getpromptresult-description)?:string;

[messages](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [PromptMessage](https://modelcontextprotocol.io/specification/2025-06-18/schema#promptmessage)\[\];

\[key:string\]:unknown;

}

The server’s response to a prompts/get request from the client.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` description

description?:string

An optional description for the prompt.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#prompts%2Flist)  `prompts/list`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listpromptsrequest)  `ListPromptsRequest`

interfaceListPromptsRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“prompts/list”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#listpromptsrequest-params)?:{cursor?:string};

}

Sent from the client to request a list of prompts and prompt templates the server has.

`Optional` params

params?:{cursor?:string}

Type declaration

- `Optional` cursor?: string

An opaque token representing the current pagination position.
If provided, the server should return results starting after this cursor.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listpromptsresult)  `ListPromptsResult`

interfaceListPromptsResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#listpromptsresult-_meta)?:{\[key:string\]:unknown};

[nextCursor](https://modelcontextprotocol.io/specification/2025-06-18/schema#listpromptsresult-nextcursor)?:string;

[prompts](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Prompt](https://modelcontextprotocol.io/specification/2025-06-18/schema#prompt)\[\];

\[key:string\]:unknown;

}

The server’s response to a prompts/list request from the client.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` nextCursor

nextCursor?:string

An opaque token representing the pagination position after the last returned result.
If present, there may be more results available.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resources%2Flist)  `resources/list`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listresourcesrequest)  `ListResourcesRequest`

interfaceListResourcesRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resources/list”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#listresourcesrequest-params)?:{cursor?:string};

}

Sent from the client to request a list of resources the server has.

`Optional` params

params?:{cursor?:string}

Type declaration

- `Optional` cursor?: string

An opaque token representing the current pagination position.
If provided, the server should return results starting after this cursor.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listresourcesresult)  `ListResourcesResult`

interfaceListResourcesResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#listresourcesresult-_meta)?:{\[key:string\]:unknown};

[nextCursor](https://modelcontextprotocol.io/specification/2025-06-18/schema#listresourcesresult-nextcursor)?:string;

[resources](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Resource](https://modelcontextprotocol.io/specification/2025-06-18/schema#resource)\[\];

\[key:string\]:unknown;

}

The server’s response to a resources/list request from the client.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` nextCursor

nextCursor?:string

An opaque token representing the pagination position after the last returned result.
If present, there may be more results available.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resources%2Fread)  `resources/read`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#readresourcerequest)  `ReadResourceRequest`

interfaceReadResourceRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resources/read”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#readresourcerequest-params):{uri:string};

}

Sent from the client to the server, to read a specific resource URI.

params

params:{uri:string}

Type declaration

- uri: string

The URI of the resource to read. The URI can use any protocol; it is up to the server how to interpret it.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#readresourceresult)  `ReadResourceResult`

interfaceReadResourceResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#readresourceresult-_meta)?:{\[key:string\]:unknown};

[contents](https://modelcontextprotocol.io/specification/2025-06-18/schema#): ( [TextResourceContents](https://modelcontextprotocol.io/specification/2025-06-18/schema#textresourcecontents) \| [BlobResourceContents](https://modelcontextprotocol.io/specification/2025-06-18/schema#blobresourcecontents))\[\];

\[key:string\]:unknown;

}

The server’s response to a resources/read request from the client.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resources%2Fsubscribe)  `resources/subscribe`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#subscriberequest)  `SubscribeRequest`

interfaceSubscribeRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resources/subscribe”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#subscriberequest-params):{uri:string};

}

Sent from the client to request resources/updated notifications from the server whenever a particular resource changes.

params

params:{uri:string}

Type declaration

- uri: string

The URI of the resource to subscribe to. The URI can use any protocol; it is up to the server how to interpret it.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resources%2Ftemplates%2Flist)  `resources/templates/list`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listresourcetemplatesrequest)  `ListResourceTemplatesRequest`

interfaceListResourceTemplatesRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resources/templates/list”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#listresourcetemplatesrequest-params)?:{cursor?:string};

}

Sent from the client to request a list of resource templates the server has.

`Optional` params

params?:{cursor?:string}

Type declaration

- `Optional` cursor?: string

An opaque token representing the current pagination position.
If provided, the server should return results starting after this cursor.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listresourcetemplatesresult)  `ListResourceTemplatesResult`

interfaceListResourceTemplatesResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#listresourcetemplatesresult-_meta)?:{\[key:string\]:unknown};

[nextCursor](https://modelcontextprotocol.io/specification/2025-06-18/schema#listresourcetemplatesresult-nextcursor)?:string;

[resourceTemplates](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [ResourceTemplate](https://modelcontextprotocol.io/specification/2025-06-18/schema#resourcetemplate)\[\];

\[key:string\]:unknown;

}

The server’s response to a resources/templates/list request from the client.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` nextCursor

nextCursor?:string

An opaque token representing the pagination position after the last returned result.
If present, there may be more results available.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#resources%2Funsubscribe)  `resources/unsubscribe`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#unsubscriberequest)  `UnsubscribeRequest`

interfaceUnsubscribeRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“resources/unsubscribe”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#unsubscriberequest-params):{uri:string};

}

Sent from the client to request cancellation of resources/updated notifications from the server. This should follow a previous resources/subscribe request.

params

params:{uri:string}

Type declaration

- uri: string

The URI of the resource to unsubscribe from.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#roots%2Flist)  `roots/list`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listrootsrequest)  `ListRootsRequest`

interfaceListRootsRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“roots/list”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#listrootsrequest-params)?:{

\_meta?:{progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown};

\[key:string\]:unknown;

};

}

Sent from the server to request a list of root URIs from the client. Roots allow
servers to ask for specific directories or files to operate on. A common example
for roots is providing a set of repositories or directories a server should operate
on.

This request is typically used when the server needs to understand the file system
structure or access specific locations that the client has permission to read from.

`Optional` params

params?:{

\_meta?:{progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown};

\[key:string\]:unknown;

}

Type declaration

- \[key: string\]:unknown

- `Optional`\_meta?: {progressToken?: [ProgressToken](https://modelcontextprotocol.io/specification/2025-06-18/schema#progresstoken);\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

  - `Optional` progressToken?:

    If specified, the caller is requesting out-of-band progress notifications for this request (as represented by notifications/progress). The value of this parameter is an opaque token that will be attached to any subsequent notifications. The receiver is not obligated to provide these notifications.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listrootsresult)  `ListRootsResult`

interfaceListRootsResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#listrootsresult-_meta)?:{\[key:string\]:unknown};

[roots](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Root](https://modelcontextprotocol.io/specification/2025-06-18/schema#root)\[\];

\[key:string\]:unknown;

}

The client’s response to a roots/list request from the server.
This result contains an array of Root objects, each representing a root directory
or file that the server can operate on.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#sampling%2Fcreatemessage)  `sampling/createMessage`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#createmessagerequest)  `CreateMessageRequest`

interfaceCreateMessageRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“sampling/createMessage”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#createmessagerequest-params):{

includeContext?:“none”\|“thisServer”\|“allServers”;

maxTokens:number;

messages: [SamplingMessage](https://modelcontextprotocol.io/specification/2025-06-18/schema#samplingmessage)\[\];

metadata?:object;

modelPreferences?: [ModelPreferences](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelpreferences);

stopSequences?:string\[\];

systemPrompt?:string;

temperature?:number;

};

}

A request from the server to sample an LLM via the client. The client has full discretion over which model to select. The client should also inform the user before beginning sampling, to allow them to inspect the request (human in the loop) and decide whether to approve it.

params

params:{

includeContext?:“none”\|“thisServer”\|“allServers”;

maxTokens:number;

messages: [SamplingMessage](https://modelcontextprotocol.io/specification/2025-06-18/schema#samplingmessage)\[\];

metadata?:object;

modelPreferences?: [ModelPreferences](https://modelcontextprotocol.io/specification/2025-06-18/schema#modelpreferences);

stopSequences?:string\[\];

systemPrompt?:string;

temperature?:number;

}

Type declaration

- `Optional` includeContext?: “none”\|“thisServer”\|“allServers”

A request to include context from one or more MCP servers (including the caller), to be attached to the prompt. The client MAY ignore this request.

- maxTokens: number

The maximum number of tokens to sample, as requested by the server. The client MAY choose to sample fewer tokens than requested.

- messages: [SamplingMessage](https://modelcontextprotocol.io/specification/2025-06-18/schema#samplingmessage)\[\]

- `Optional` metadata?: object

Optional metadata to pass through to the LLM provider. The format of this metadata is provider-specific.

- `Optional` modelPreferences?:

The server’s preferences for which model to select. The client MAY ignore these preferences.

- `Optional` stopSequences?: string\[\]

- `Optional` systemPrompt?: string

An optional system prompt the server wants to use for sampling. The client MAY modify or omit this prompt.

- `Optional` temperature?: number

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#createmessageresult)  `CreateMessageResult`

interfaceCreateMessageResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#createmessageresult-_meta)?:{\[key:string\]:unknown};

[content](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [TextContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#textcontent) \| [ImageContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#imagecontent) \| [AudioContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#audiocontent);

[model](https://modelcontextprotocol.io/specification/2025-06-18/schema#createmessageresult-model):string;

[role](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Role](https://modelcontextprotocol.io/specification/2025-06-18/schema#role);

[stopReason](https://modelcontextprotocol.io/specification/2025-06-18/schema#createmessageresult-stopreason)?:string;

\[key:string\]:unknown;

}

The client’s response to a sampling/create\_message request from the server. The client should inform the user before returning the sampled message, to allow them to inspect the response (human in the loop) and decide whether to allow the server to see it.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

model

model:string

The name of the model that generated the message.

`Optional` stopReason

stopReason?:string

The reason why sampling stopped, if known.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#tools%2Fcall)  `tools/call`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#calltoolrequest)  `CallToolRequest`

interfaceCallToolRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“tools/call”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#):{arguments?:{\[key:string\]:unknown};name:string};

}

Used by the client to invoke a tool provided by the server.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#calltoolresult)  `CallToolResult`

interfaceCallToolResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#calltoolresult-_meta)?:{\[key:string\]:unknown};

[content](https://modelcontextprotocol.io/specification/2025-06-18/schema#calltoolresult-content): [ContentBlock](https://modelcontextprotocol.io/specification/2025-06-18/schema#contentblock)\[\];

[isError](https://modelcontextprotocol.io/specification/2025-06-18/schema#calltoolresult-iserror)?:boolean;

[structuredContent](https://modelcontextprotocol.io/specification/2025-06-18/schema#calltoolresult-structuredcontent)?:{\[key:string\]:unknown};

\[key:string\]:unknown;

}

The server’s response to a tool call.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

content

content: [ContentBlock](https://modelcontextprotocol.io/specification/2025-06-18/schema#contentblock)\[\]

A list of content objects that represent the unstructured result of the tool call.

`Optional` isError

isError?:boolean

Whether the tool call ended in an error.

If not set, this is assumed to be false (the call was successful).

Any errors that originate from the tool SHOULD be reported inside the result
object, with `isError` set to true, _not_ as an MCP protocol-level error
response. Otherwise, the LLM would not be able to see that an error occurred
and self-correct.

However, any errors in _finding_ the tool, an error indicating that the
server does not support tool calls, or any other exceptional conditions,
should be reported as an MCP error response.

`Optional` structuredContent

structuredContent?:{\[key:string\]:unknown}

An optional JSON object that represents the structured result of the tool call.

## [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#tools%2Flist)  `tools/list`

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listtoolsrequest)  `ListToolsRequest`

interfaceListToolsRequest{

[method](https://modelcontextprotocol.io/specification/2025-06-18/schema#):“tools/list”;

[params](https://modelcontextprotocol.io/specification/2025-06-18/schema#listtoolsrequest-params)?:{cursor?:string};

}

Sent from the client to request a list of tools the server has.

`Optional` params

params?:{cursor?:string}

Type declaration

- `Optional` cursor?: string

An opaque token representing the current pagination position.
If provided, the server should return results starting after this cursor.

### [​](https://modelcontextprotocol.io/specification/2025-06-18/schema\#listtoolsresult)  `ListToolsResult`

interfaceListToolsResult{

[\_meta](https://modelcontextprotocol.io/specification/2025-06-18/schema#listtoolsresult-_meta)?:{\[key:string\]:unknown};

[nextCursor](https://modelcontextprotocol.io/specification/2025-06-18/schema#listtoolsresult-nextcursor)?:string;

[tools](https://modelcontextprotocol.io/specification/2025-06-18/schema#): [Tool](https://modelcontextprotocol.io/specification/2025-06-18/schema#tool)\[\];

\[key:string\]:unknown;

}

The server’s response to a tools/list request from the client.

`Optional`\_meta

\_meta?:{\[key:string\]:unknown}

See \[specification/2025-06-18/basic/index#general-fields\] for notes on \_meta usage.

`Optional` nextCursor

nextCursor?:string

An opaque token representing the pagination position after the last returned result.
If present, there may be more results available.