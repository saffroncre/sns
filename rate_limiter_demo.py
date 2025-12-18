"""
Simple token-bucket rate limiter demo for a chat service.

Run: python rate_limiter_demo.py

This script simulates requests from users and demonstrates
allow/deny decisions based on a per-user token bucket.
"""
import time
import threading


class TokenBucket:
    def __init__(self, capacity: int, refill_rate_per_sec: float):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate_per_sec
        self.last = time.monotonic()
        self.lock = threading.Lock()

    def allow(self, cost: int = 1) -> bool:
        with self.lock:
            now = time.monotonic()
            elapsed = now - self.last
            self.last = now
            # Refill tokens
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            if self.tokens >= cost:
                self.tokens -= cost
                return True
            return False


class RateLimiter:
    def __init__(self, capacity: int, refill_rate_per_sec: float):
        self.capacity = capacity
        self.refill_rate = refill_rate_per_sec
        self.buckets = {}
        self.lock = threading.Lock()

    def _get_bucket(self, key: str) -> TokenBucket:
        with self.lock:
            if key not in self.buckets:
                self.buckets[key] = TokenBucket(self.capacity, self.refill_rate)
            return self.buckets[key]

    def allow_request(self, key: str, cost: int = 1) -> bool:
        return self._get_bucket(key).allow(cost)


def simulate_requests(limiter: RateLimiter, key: str, interval: float, count: int):
    results = []
    for i in range(count):
        allowed = limiter.allow_request(key)
        ts = time.strftime('%H:%M:%S')
        results.append((i + 1, ts, allowed))
        print(f"[{ts}] req #{i+1} from {key}: {'ALLOWED' if allowed else 'BLOCKED'}")
        time.sleep(interval)
    return results


if __name__ == '__main__':
    # Configuration: allow bursts up to 5, refill 1 token/second
    limiter = RateLimiter(capacity=5, refill_rate_per_sec=1.0)

    print('Simulating 10 rapid requests from user "alice" (interval 0.2s)')
    simulate_requests(limiter, key='alice', interval=0.2, count=10)

    print('\nSimulating slower requests from user "bob" (interval 1.5s)')
    simulate_requests(limiter, key='bob', interval=1.5, count=6)
