#!/usr/bin/env python3
"""
ASA Ticket Minting Script

This script demonstrates how artists can mint NFT tickets as Algorand Standard Assets (ASAs).
Each ticket is a 1-of-1 NFT with event metadata.
"""

import json
import logging
from typing import Optional

from algosdk import account, mnemonic
from algosdk.future import transaction
from algosdk.v2client import algod
from algokit_utils import AlgorandClient, AlgoAmount

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TicketMinter:
    """Handles ASA ticket minting operations"""
    
    def __init__(self, client: AlgorandClient):
        self.client = client
        self.algod_client = client.client
    
    def create_artist_account(self) -> tuple[str, str]:
        """Create a new artist account with funding"""
        # Generate new account
        private_key, address = account.generate_account()
        mnemonic_phrase = mnemonic.from_private_key(private_key)
        
        logger.info(f"Created artist account: {address}")
        logger.info(f"Mnemonic: {mnemonic_phrase}")
        
        # Fund the account from environment
        self.client.account.ensure_funded_from_environment(
            account_to_fund=address,
            min_spending_balance=AlgoAmount.from_algo(5)
        )
        
        return address, mnemonic_phrase
    
    def mint_ticket_nft(
        self,
        artist_address: str,
        artist_private_key: str,
        event_name: str,
        ticket_name: str,
        metadata_url: Optional[str] = None
    ) -> int:
        """Mint a 1-of-1 NFT ticket
        
        Args:
            artist_address: Address of the artist
            artist_private_key: Private key of the artist
            event_name: Name of the event
            ticket_name: Name of the ticket
            metadata_url: Optional IPFS URL for metadata
            
        Returns:
            Asset ID of the minted ticket
        """
        # Get suggested parameters
        params = self.algod_client.suggested_params()
        
        # Create metadata hash (optional)
        metadata_hash = None
        if metadata_url:
            # In a real implementation, you would hash the metadata
            metadata_hash = b"metadata_hash_placeholder"
        
        # Create ASA configuration transaction
        txn = transaction.AssetConfigTxn(
            sender=artist_address,
            sp=params,
            total=1,  # Only one unit (NFT)
            decimals=0,  # Not divisible
            default_frozen=False,  # Allow transfers
            unit_name="TIX",  # Ticket identifier
            asset_name=f"{event_name}-{ticket_name}",  # Event name
            manager=artist_address,  # Can modify asset
            reserve=artist_address,  # Uncirculated supply holder
            freeze=artist_address,  # Can freeze transfers
            clawback=artist_address,  # Can revoke asset
            url=metadata_url or "",  # Metadata location
            metadata_hash=metadata_hash  # Optional metadata hash
        )
        
        # Sign and submit transaction
        signed_txn = txn.sign(artist_private_key)
        tx_id = self.algod_client.send_transaction(signed_txn)
        
        # Wait for confirmation
        result = transaction.wait_for_confirmation(self.algod_client, tx_id, 4)
        
        # Get asset ID from transaction result
        asset_id = result['asset-index']
        
        logger.info(f"Successfully minted ticket NFT!")
        logger.info(f"Asset ID: {asset_id}")
        logger.info(f"Event: {event_name}")
        logger.info(f"Ticket: {ticket_name}")
        logger.info(f"Transaction ID: {tx_id}")
        
        return asset_id
    
    def get_asset_info(self, asset_id: int) -> dict:
        """Get information about an asset"""
        try:
            asset_info = self.algod_client.asset_info(asset_id)
            return asset_info
        except Exception as e:
            logger.error(f"Error getting asset info: {e}")
            return {}


def main():
    """Main function to demonstrate ticket minting"""
    # Initialize Algorand client
    client = AlgorandClient.from_environment()
    
    # Create ticket minter
    minter = TicketMinter(client)
    
    # Create artist account
    artist_address, artist_mnemonic = minter.create_artist_account()
    
    # Mint a concert ticket NFT
    event_name = "Concert-2025"
    ticket_name = "VIP-Front-Row"
    metadata_url = "ipfs://QmYourMetadataHashHere"
    
    asset_id = minter.mint_ticket_nft(
        artist_address=artist_address,
        artist_private_key=mnemonic.to_private_key(artist_mnemonic),
        event_name=event_name,
        ticket_name=ticket_name,
        metadata_url=metadata_url
    )
    
    # Get and display asset information
    asset_info = minter.get_asset_info(asset_id)
    if asset_info:
        logger.info(f"Asset Details:")
        logger.info(f"  Name: {asset_info.get('params', {}).get('name', 'N/A')}")
        logger.info(f"  Unit: {asset_info.get('params', {}).get('unit-name', 'N/A')}")
        logger.info(f"  Total Supply: {asset_info.get('params', {}).get('total', 'N/A')}")
        logger.info(f"  Decimals: {asset_info.get('params', {}).get('decimals', 'N/A')}")
        logger.info(f"  Manager: {asset_info.get('params', {}).get('manager', 'N/A')}")
    
    # Generate explorer link
    explorer_url = f"https://testnet.algoexplorer.io/asset/{asset_id}"
    logger.info(f"View on AlgoExplorer: {explorer_url}")
    
    return {
        "artist_address": artist_address,
        "artist_mnemonic": artist_mnemonic,
        "asset_id": asset_id,
        "explorer_url": explorer_url
    }


if __name__ == "__main__":
    result = main()
    print(f"\nMinting completed successfully!")
    print(f"Artist Address: {result['artist_address']}")
    print(f"Asset ID: {result['asset_id']}")
    print(f"Explorer URL: {result['explorer_url']}")
