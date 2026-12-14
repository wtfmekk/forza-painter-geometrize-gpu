package gpu

import (
	"forza-painter-geometrize-go/internal/model"
	"os"
	"testing"
)

// Compare each result with the same candidate evaluated in a batch too small
// to group. Consume slots out of order and reuse them at different sizes.
func TestOpenCLTileOrder(t *testing.T) {
	if os.Getenv("TEST_OPENCL") != "1" {
		t.Skip("set TEST_OPENCL=1 on a machine with OpenCL")
	}
	const w, h = 1091, 161
	target := make([]float32, w*h*4)
	current := make([]float32, len(target))
	mask := make([]uint8, w*h)
	for i := range mask {
		mask[i] = uint8(i%3 + 1)
		for j := 0; j < 4; j++ {
			target[4*i+j] = float32((i*17+j*31)%251) / 250
			current[4*i+j] = float32((i*13+j*23)%239) / 238
		}
	}
	e, err := NewEvaluator(target, current, mask, w, h, 6000, 64)
	if err != nil {
		t.Fatal(err)
	}
	defer e.Close()
	e.SetUseWorkGroupEval(true)
	for pass, sizes := range [][3]int{{4096, 5003, 4095}, {17, 4096, 6000}} {
		var batches [3][]model.Candidate
		var want [3][]EvalResult
		var tickets [3]EvalTicket
		for j, n := range sizes {
			for i := 0; i < n; i++ {
				batches[j] = append(batches[j], model.Candidate{X: float32((i*127 + pass + j) % w), Y: float32((i*53 + j) % h), RX: float32(i%21 + 1), RY: float32(i%9 + 1), A: 0.75, Theta: float32(i % 360), ShapeType: 1})
			}
			for start := 0; start < n; start += 3000 {
				r, err := e.Evaluate(batches[j][start:min(start+3000, n)])
				if err != nil {
					t.Fatal(err)
				}
				want[j] = append(want[j], r...)
			}
		}
		for i, b := range batches {
			tickets[i], err = e.SubmitEval(b)
			if err != nil {
				t.Fatal(err)
			}
		}
		for _, j := range []int{2, 0, 1} {
			got, err := e.WaitEval(tickets[j])
			if err != nil {
				t.Fatal(err)
			}
			if len(got) != len(want[j]) {
				t.Fatal("wrong result count")
			}
			for i, r := range got {
				if r != want[j][i] {
					t.Fatalf("pass %d batch %d index %d: got %v want %v", pass, j, i, r, want[j][i])
				}
			}
		}
	}
}
