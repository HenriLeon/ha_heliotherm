"""Read-only benchmark. Disable all other clients before running."""
import argparse
import json
import statistics
import time

from test_native_addresses import PACKAGE, NativeTcpHeatpump, read_addresses

# Fixed workload, identical at every delay; no commands or sensitive addresses.
ADDRESSES = ([('MP', n) for n in (0,1,2,3,4,5,6,7,8,9,12,13,14,15,20,21,22,23,24,25,29,30,31,41,51,52,53,54,55,56,57,58,59,60,62,63,65,66,67,68,75,83,84,85,86,87,88,89,90,92,106)] +
             [('SP', n) for n in (10,11,12,13,28,33,34,37,44,45,48,69,71,72,74,75,76,80,81,82,83,84,85,86,153,155,156,158,159,161,162,164,165,167,168,170,171,172,173,174,199,209,210,211,213,214,220,245,247)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host')
    parser.add_argument('--delay-ms', type=int, choices=(200,100,50,25,0), default=200)
    parser.add_argument('--rounds', type=int, choices=range(1,6), default=3)
    args = parser.parse_args()
    catalogue = json.loads((PACKAGE / 'parameter_catalogue.json').read_text(encoding='utf-8'))
    index = {(p['type'], p['number']): p for p in catalogue['parameters']}
    requests = [(k,n,index[k,n]['controller_name']) for k,n in ADDRESSES]
    assert len(requests) == len(set(ADDRESSES)) == 100
    durations = []
    print(f'Read-only benchmark: {len(requests)} parameters, delay={args.delay_ms} ms, rounds={args.rounds}', flush=True)
    for i in range(args.rounds):
        hp = NativeTcpHeatpump(f'socket://{args.host}:502', timeout=5)
        start = time.monotonic()
        try:
            results = read_addresses(hp, requests, delay=args.delay_ms/1000)
        except Exception as exc:
            print(f'Round {i+1}: ABORTED ({type(exc).__name__}: {exc})')
            return 1
        elapsed = time.monotonic() - start
        missing = [(k,n) for k,n,_ in requests if results.get((k,n)) is None]
        print(f'Round {i+1}: {len(requests)-len(missing)}/{len(requests)} valid; {elapsed:.3f} s', flush=True)
        if missing:
            print(f'Invalid or missing addresses: {missing}; stopping.')
            return 1
        durations.append(elapsed)
        if i+1 < args.rounds:
            time.sleep(max(5, 60-elapsed))
    print(f'Summary: {len(durations)} successful sessions; min={min(durations):.3f} s; median={statistics.median(durations):.3f} s; max={max(durations):.3f} s')
    print(f'Worst observed polling load: {max(durations)/60*100:.1f}% of 60 s')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
