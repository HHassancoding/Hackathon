# NFT Ticketing dApp - Algorand Implementation

A complete NFT ticketing marketplace built on Algorand using AlgoKit and Python. This dApp enables artists to mint ticket NFTs and users to purchase them atomically through smart contracts.

## 🎯 Features

- **ASA NFT Tickets**: 1-of-1 NFT tickets minted as Algorand Standard Assets
- **Atomic Transactions**: Trustless ticket purchases using transaction groups
- **Smart Contract Marketplace**: Custom contract handling payment + asset transfer
- **Box Storage**: Efficient storage of ticket listings
- **Inner Transactions**: Contract-managed asset transfers
- **Complete Demo**: End-to-end demonstration script

## 🏗️ Architecture

### Core Components

1. **Smart Contract** (`contract.py`)
   - `list_ticket()`: Artists list tickets for sale
   - `buy_ticket()`: Atomic purchase with inner transactions
   - `get_listing()`: View ticket information
   - `cancel_listing()`: Cancel ticket listings

2. **ASA Minting** (`mint_ticket.py`)
   - Mint 1-of-1 NFT tickets
   - Event metadata support
   - Account management

3. **Atomic Purchasing** (`buy_ticket.py`)
   - Transaction group creation
   - Asset opt-in handling
   - Ownership verification

4. **Complete Demo** (`demo.py`)
   - End-to-end flow demonstration
   - Account setup and funding
   - Transaction verification

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- AlgoKit installed (`pipx install algokit`)
- LocalNet running (`algokit localnet start`)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd AlgoEasyA-ProjectX

# Install dependencies
poetry install

# Start LocalNet
algokit localnet start
```

### Running the Demo

```bash
# Run the complete demo
python demo.py

# Or run individual components
python mint_ticket.py    # Mint a ticket NFT
python buy_ticket.py     # Purchase a ticket
```

### Testing

```bash
# Run contract tests
poetry run pytest tests/

# Run with coverage
poetry run pytest --cov=smart_contracts tests/
```

## 📋 Usage Examples

### 1. Mint a Ticket NFT

```python
from mint_ticket import TicketMinter
from algokit_utils import AlgorandClient

client = AlgorandClient.from_environment()
minter = TicketMinter(client)

# Create artist account
artist_address, artist_mnemonic = minter.create_artist_account()

# Mint ticket
asset_id = minter.mint_ticket_nft(
    artist_address=artist_address,
    artist_private_key=mnemonic.to_private_key(artist_mnemonic),
    event_name="Concert-2025",
    ticket_name="VIP-Front-Row"
)
```

### 2. Purchase a Ticket Atomically

```python
from buy_ticket import TicketBuyer
from algokit_utils import AlgorandClient

client = AlgorandClient.from_environment()
buyer = TicketBuyer(client)

# Create buyer account
buyer_address, buyer_mnemonic = buyer.create_buyer_account()

# Opt into asset
buyer.opt_into_asset(buyer_address, buyer_private_key, asset_id)

# Purchase atomically
tx_id = buyer.buy_ticket_atomically(
    buyer_address=buyer_address,
    buyer_private_key=buyer_private_key,
    contract_address=contract_address,
    app_id=app_id,
    asset_id=asset_id,
    payment_amount=1000000  # 1 ALGO
)
```

## 🔧 Smart Contract Methods

### `list_ticket(asset_id, price, seller)`
Lists a ticket NFT for sale in the marketplace.

**Parameters:**
- `asset_id`: Asset ID of the ticket NFT
- `price`: Price in microALGOs (minimum 0.001 ALGO)
- `seller`: Address of the ticket seller

### `buy_ticket(asset_id, payment)`
Purchases a ticket atomically using inner transactions.

**Parameters:**
- `asset_id`: Asset ID of the ticket to purchase
- `payment`: Payment amount in microALGOs

**Returns:** Atomic transfer of ASA ticket to buyer

### `get_listing(asset_id)`
Retrieves ticket listing information.

**Returns:** `(price, seller_address, is_active)`

### `cancel_listing(asset_id, seller)`
Cancels an active ticket listing.

## 🛡️ Security Features

- **Atomic Transactions**: All-or-nothing execution
- **Fee Pooling**: Inner transactions use caller's fees
- **Input Validation**: Price and seller validation
- **Box Storage**: Secure listing data storage
- **Authorization Checks**: Seller-only operations

## 📊 Transaction Flow

```mermaid
sequenceDiagram
    participant A as Artist
    participant C as Contract
    participant B as Buyer
    participant N as Network

    A->>N: Mint ASA NFT Ticket
    A->>C: list_ticket(asset_id, price)
    C->>N: Store listing in box
    B->>N: Opt into ASA
    B->>N: Payment + App Call (atomic group)
    C->>N: Inner Asset Transfer (ASA to buyer)
    C->>N: Inner Payment (ALGO to seller)
    C->>N: Mark listing as sold
```

## 🔍 Verification

All transactions can be verified on AlgoExplorer:

- **Asset Creation**: `https://testnet.algoexplorer.io/asset/{asset_id}`
- **Purchase Transaction**: `https://testnet.algoexplorer.io/tx/{tx_id}`
- **Contract Address**: `https://testnet.algoexplorer.io/address/{contract_address}`

## 🧪 Testing Strategy

- **Unit Tests**: Contract method testing with algopy-testing
- **Integration Tests**: End-to-end flow testing
- **Edge Cases**: Insufficient funds, wrong parameters
- **Security Tests**: Authorization and validation

## 📈 Performance Considerations

- **Box Storage**: Efficient 41-byte listing records
- **Inner Transactions**: Minimal fee overhead
- **Atomic Groups**: Single network round-trip
- **Asset Opt-in**: Required before purchase

## 🚀 Deployment

### LocalNet (Development)
```bash
algokit project deploy localnet
```

### TestNet (Testing)
```bash
algokit project deploy testnet
```

### MainNet (Production)
```bash
algokit project deploy mainnet
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Algorand Foundation for blockchain infrastructure
- AlgoKit team for development tools
- Puya team for Python smart contract support

---

**Built for Algorand Hackathon** 🏆

Demonstrates atomic transactions, inner transactions, ASA management, and box storage in a complete NFT ticketing marketplace.