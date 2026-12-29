# Signal Witness

**Can the order of three records change a result that should give each one equal weight?**

This Python prototype runs one scientific control on two synthetic examples. A plausible running average passes every one-record and two-record example in the demo. It breaks on the third record.

## Try it

Use Python 3.10 or newer from this directory. No installation, network, data download or API key is needed.

```sh
python demo.py
python -m unittest -v
python demo.py --json
```

The first command summarizes the experiment. The second runs the tests. The third prints the input, order, expected value, observed value and status for every case. The deliberately faulty function should fail the scientific check. The unit tests should pass.

| Quantity | Three inputs | Correct result | Results from the faulty update |
| --- | --- | ---: | --- |
| Mean trial power | Single-sample amplitudes of 0, 0 and 3 | 3 | 2.25 or 4.5 |
| Equal-station mean temperature | 10, 13 and 19 °C | 14 °C | 13, 13.75 or 15.25 °C |

## Why three?

The faulty procedure averages the previous estimate with each new value. On the third update, the three weights become 1/4, 1/4 and 1/2. The correct update adds the difference between the latest value and the previous mean divided by the number of records seen.

The EEG example computes (0² + 0² + 3²) / 3. The station example computes (10 + 13 + 19) / 3. The input formats and scientific meaning differ. Both use the same control and the same deliberately planted averaging error.

The control tries all six index orders and checks each against a separately supplied answer. Two recordings in the first example have equal values, so there are only three distinct numerical sequences. The six orders are related probes of one program, not independent experiments. Checking order alone would let a constant wrong answer pass.

## Use your own function

```python
from signal_witness import check_equal_weight

def my_average(numbers):
    return sum(numbers) / len(numbers)

report = check_equal_weight(my_average, [10, 13, 19], expected=14)
assert all(case["status"] == "pass" for case in report), report
```

Supply three records, a deterministic function taking a list and returning a finite Python float or integer, and an independently derived target. Set the absolute tolerance to fit your units. The default is 1e-9. The control passes a fresh deep copy for each call. Mismatches, invalid outputs and execution errors have separate statuses. A crash provides no evidence about the proposed mechanism. Run only trusted code because the function runs in your own Python process.

## Scope

Does the enormous space of scientific software failures possess a substantially lower-dimensional structure? One practical question is whether the same experiment can expose a shared mistake in different fields.

This is a constructed demonstration with one known defect. It shows how to reuse a check. It does not establish a general theory, estimate real-world failure rates or validate an entire analysis. The example measures mean square in a window. It does not compute an EEG spectrum. Equal weighting of stations is appropriate only when the target is the mean of those stations. A regional area-weighted estimate needs a different reference. Skip this control for order-dependent filters or intentionally recency-weighted estimates.

## Project

Signal Witness is an exploratory research prototype by Nayef Ahmar, PhD, developed with AI assistance. The code and examples are released under the MIT License.
