"""Utility: generate a new TON wallet address for receiving payouts.

Workers can use this to create a wallet if they don't have one.
For the service wallet, use your payment provider's dashboard.
"""

import asyncio

from tonutils.wallet import WalletV4R2


async def main():
    wallet, public_key, private_key, seed = WalletV4R2.create()

    print("=" * 50)
    print("TON Wallet Generated (WalletV4R2)")
    print("=" * 50)
    print()
    print(f"Address: {wallet.address}")
    print()
    print("Seed phrase (keep private!):")
    print(" ".join(seed))
    print()
    print("Save the address to use with RMT Payout.")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
