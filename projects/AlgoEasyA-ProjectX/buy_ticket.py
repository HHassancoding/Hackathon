#!/usr/bin/env python3
"""
Ticket Purchase Script

This script demonstrates atomic ticket purchasing using transaction groups.
The buyer sends ALGO payment and receives the ASA ticket atomically.
"""

import logging
from typing import Optional

from algosdk import account, mnemonic
from algosdk.future import transaction
from algosdk.v2client import algod
from algokit_utils import AlgorandClient, AlgoAmount

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TicketBuyer:
    """Handles atomic ticket purchasing operations"""
    
    def __init__(self, client: AlgorandClient):
        self.client = client
        self.algod_client = client.client
    
    def create_buyer_account(self) -> tuple[str, str]:
        """Create a new buyer account with funding"""
        # Generate new account
        private_key, address = account.generate_account()
        mnemonic_phrase = mnemonic.from_private_key(private_key)
        
        logger.info(f"Created buyer account: {address}")
        logger.info(f"Mnemonic: {mnemonic_phrase}")
        
        # Fund the account from environment
        self.client.account.ensure_funded_from_environment(
            account_to_fund=address,
            min_spending_balance=AlgoAmount.from_algo(10)
        )
        
        return address, mnemonic_phrase
    
    def opt_into_asset(self, buyer_address: str, buyer_private_key: str, asset_id: int) -> str:
        """Opt buyer into the ASA"""
        # Get suggested parameters
        params = self.algod_client.suggested_params()
        
        # Create asset opt-in transaction
        opt_in_txn = transaction.AssetOptInTxn(
            sender=buyer_address,
            sp=params,
            index=asset_id
        )
        
        # Sign and submit transaction
        signed_txn = opt_in_txn.sign(buyer_private_key)
        tx_id = self.algod_client.send_transaction(signed_txn)
        
        # Wait for confirmation
        transaction.wait_for_confirmation(self.algod_client, tx_id, 4)
        
        logger.info(f"Successfully opted into asset {asset_id}")
        return tx_id
    
    def buy_ticket_atomically(
        self,
        buyer_address: str,
        buyer_private_key: str,
        contract_address: str,
        app_id: int,
        asset_id: int,
        payment_amount: int
    ) -> str:
        """Purchase ticket using atomic transaction group
        
        Args:
            buyer_address: Address of the buyer
            buyer_private_key: Private key of the buyer
            contract_address: Address of the smart contract
            app_id: Application ID of the smart contract
            asset_id: Asset ID of the ticket
            payment_amount: Payment amount in microALGOs
            
        Returns:
            Transaction group ID
        """
        # Get suggested parameters
        params = self.algod_client.suggested_params()
        
        # Create payment transaction (buyer -> contract)
        payment_txn = transaction.PaymentTxn(
            sender=buyer_address,
            sp=params,
            receiver=contract_address,
            amt=payment_amount
        )
        
        # Create application call transaction
        app_call_txn = transaction.ApplicationCallTxn(
            sender=buyer_address,
            sp=params,
            index=app_id,
            on_complete=transaction.OnComplete.NoOpOC,
            app_args=[
                b"buy_ticket",
                asset_id.to_bytes(8, 'big')
            ],
            foreign_assets=[asset_id]
        )
        
        # Group transactions
        group_id = transaction.calculate_group_id([payment_txn, app_call_txn])
        payment_txn.group = group_id
        app_call_txn.group = group_id
        
        # Sign transactions
        signed_payment = payment_txn.sign(buyer_private_key)
        signed_app_call = app_call_txn.sign(buyer_private_key)
        
        # Submit transaction group
        signed_group = [signed_payment, signed_app_call]
        tx_id = self.algod_client.send_transactions(signed_group)
        
        # Wait for confirmation
        result = transaction.wait_for_confirmation(self.algod_client, tx_id, 4)
        
        logger.info(f"Successfully purchased ticket!")
        logger.info(f"Transaction Group ID: {tx_id}")
        logger.info(f"Payment Amount: {payment_amount} microALGOs")
        logger.info(f"Asset ID: {asset_id}")
        
        return tx_id
    
    def verify_asset_ownership(self, buyer_address: str, asset_id: int) -> bool:
        """Verify that the buyer owns the asset"""
        try:
            account_info = self.algod_client.account_info(buyer_address)
            assets = account_info.get('assets', [])
            
            for asset in assets:
                if asset['asset-id'] == asset_id and asset['amount'] > 0:
                    logger.info(f"Buyer {buyer_address} owns {asset['amount']} units of asset {asset_id}")
                    return True
            
            logger.warning(f"Buyer {buyer_address} does not own asset {asset_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error verifying asset ownership: {e}")
            return False


def main():
    """Main function to demonstrate ticket purchasing"""
    # Initialize Algorand client
    client = AlgorandClient.from_environment()
    
    # Create ticket buyer
    buyer = TicketBuyer(client)
    
    # Create buyer account
    buyer_address, buyer_mnemonic = buyer.create_buyer_account()
    
    # Example parameters (these would come from the listing)
    contract_address = "YOUR_CONTRACT_ADDRESS"  # Replace with actual contract address
    app_id = 123  # Replace with actual app ID
    asset_id = 456  # Replace with actual asset ID
    payment_amount = 1000000  # 1 ALGO in microALGOs
    
    # Opt into the asset
    buyer.opt_into_asset(
        buyer_address=buyer_address,
        buyer_private_key=mnemonic.to_private_key(buyer_mnemonic),
        asset_id=asset_id
    )
    
    # Purchase ticket atomically
    tx_id = buyer.buy_ticket_atomically(
        buyer_address=buyer_address,
        buyer_private_key=mnemonic.to_private_key(buyer_mnemonic),
        contract_address=contract_address,
        app_id=app_id,
        asset_id=asset_id,
        payment_amount=payment_amount
    )
    
    # Verify ownership
    ownership_verified = buyer.verify_asset_ownership(buyer_address, asset_id)
    
    # Generate explorer link
    explorer_url = f"https://testnet.algoexplorer.io/tx/{tx_id}"
    logger.info(f"View transaction on AlgoExplorer: {explorer_url}")
    
    return {
        "buyer_address": buyer_address,
        "buyer_mnemonic": buyer_mnemonic,
        "transaction_id": tx_id,
        "asset_id": asset_id,
        "ownership_verified": ownership_verified,
        "explorer_url": explorer_url
    }


if __name__ == "__main__":
    result = main()
    print(f"\nPurchase completed successfully!")
    print(f"Buyer Address: {result['buyer_address']}")
    print(f"Transaction ID: {result['transaction_id']}")
    print(f"Asset ID: {result['asset_id']}")
    print(f"Ownership Verified: {result['ownership_verified']}")
    print(f"Explorer URL: {result['explorer_url']}")
