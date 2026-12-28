// Run alongside the pinned Reader source in a disposable Linux checkout.
package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

type response struct {
	Status  int
	Headers http.Header
	Body    string
}

type capture struct {
	Bundle                string
	Bytes                 int
	Expected              string
	Validate, Ready, Page response
}

func TestCaptureLab(t *testing.T) {
	dir := t.TempDir()
	get := func(path string) response {
		w := httptest.NewRecorder()
		render(dir, w, httptest.NewRequest("GET", path, nil))
		return response{w.Code, w.Result().Header, w.Body.String()}
	}
	write := func(file, data string) {
		path := filepath.Join(dir, file+".json")
		if data == "" {
			if err := os.Remove(path); err != nil && !os.IsNotExist(err) {
				t.Fatal(err)
			}
		} else if err := os.WriteFile(path, []byte(data), 0600); err != nil {
			t.Fatal(err)
		}
	}
	bundle := func(edition Edition) string {
		var b strings.Builder
		enc := json.NewEncoder(&b)
		enc.SetEscapeHTML(false)
		enc.SetIndent("", "  ")
		if err := enc.Encode(edition); err != nil {
			t.Fatal(err)
		}
		return b.String()
	}
	edition := Edition{
		Tag: "v1.6.0", Commit: strings.Repeat("a1", 20),
		Readme:    "Check the host budget before updating demo-site.",
		Guide:     "Reserve capacity for demo-api during the update.",
		Host:      `{"capacity":{"memoryMiB":512}}`,
		Candidate: `{"name":"demo-site","resources":{"memoryMiB":128}}`,
	}
	original := bundle(edition)
	edition.Tag, edition.Commit = "v1.7.0", strings.Repeat("b2", 20)
	edition.Guide = "Start the replacement before stopping the old site. Peak memory is 384 MiB."
	approved := bundle(edition)
	edition.Readme = "Display <strong>demo-site</strong> & <em>demo-api</em> as literal text."
	markup := bundle(edition)
	edition.Guide = ""
	inputs := map[string]string{
		"current": original, "valid": approved, "markup": markup, "missing": "",
		"field": bundle(edition), "malformed": strings.TrimSuffix(approved, "}\n"),
		"oversize": approved + strings.Repeat(" ", 524289-len(approved)),
		"mismatch": strings.Replace(approved, "384 MiB", "256 MiB", 1),
	}
	results := map[string]capture{}
	for id, data := range inputs {
		write("current", original)
		write("candidate", data)
		validation := get("/validate")
		if get("/ready").Body != fmt.Sprintf("%x\n", sha256.Sum256([]byte(original))) || get("/").Status != 200 {
			t.Fatalf("staging %s changed current edition", id)
		}
		// Replay the same bytes in isolation as current to capture rendering and readiness.
		write("current", data)
		ready, page := get("/ready"), get("/")
		if ready.Status != validation.Status || ready.Body != validation.Body || page.Status != ready.Status {
			t.Fatalf("inconsistent capture for %s", id)
		}
		expected := approved
		if id == "markup" || id == "current" {
			expected = data
		}
		results[id] = capture{strings.TrimRight(data, " "), len(data),
			fmt.Sprintf("%x", sha256.Sum256([]byte(expected))), validation, ready, page}
	}
	raw, err := json.Marshal(results)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile("captures.json", raw, 0600); err != nil {
		t.Fatal(err)
	}
}
