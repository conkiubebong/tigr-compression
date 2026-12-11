// gzhdr decodes a gzip file with Go's compress/gzip and prints the header fields and the body,
// so a test can check what a Tigr encoder wrote: gzhdr FILE
package main

import (
	"compress/gzip"
	"fmt"
	"io"
	"os"
)

func main() {
	f, err := os.Open(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer f.Close()
	r, err := gzip.NewReader(f)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	body, err := io.ReadAll(r)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Printf("name=%s comment=%s mtime=%d os=%d body=%s\n", r.Name, r.Comment, r.ModTime.Unix(), r.OS, body)
}
