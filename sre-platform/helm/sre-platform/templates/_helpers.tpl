{{- define "sre-platform.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- define "sre-platform.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "sre-platform.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- define "sre-platform.labels" -}}
app.kubernetes.io/name: {{ include "sre-platform.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}
