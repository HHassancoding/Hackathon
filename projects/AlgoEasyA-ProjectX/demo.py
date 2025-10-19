#!/usr/bin/env python3
"""
Complete NFT Ticketing dApp Demo

This script demonstrates the complete flow:
1. Artist mints ticket NFT
2. Artist deploys and lists ticket in smart contract
3. User purchases ticket atomically
4. Verification of ownership transfer
"""

import json
import logging
from typing import Dict, Any

from algosdk import account, mnemonic
from algosdk.future import transaction
from algokit_utils import AlgorandClient, AlgoAmount

# Import our custom modules
from mint_ticket import TicketMinter
from buy_ticket import TicketBuyer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TicketMarketplaceDemo:
    """Complete demo of the NFT ticketing marketplace"""
    
    def __init__(self):
        self.client = AlgorandClient.from_environment()
        self.minter = TicketMinter(self.client)
        self.buyer = TicketBuyer(self.client)
        
        # Demo state
        self.artist_address = None
        self.artist_private_key = None
        self.buyer_address = None
        self.buyer_private_key = None
        self.asset_id = None
        self.app_id = None
        self.contract_address = None
    
    def setup_accounts(self) -> Dict[str, str]:
        """Set up artist and buyer accounts"""
        logger.info("=== Setting up accounts ===")
        
        # Create artist account
        self.artist_address, artist_mnemonic = self.minter.create_artist_account()
        self.artist_private_key = mnemonic.to_private_key(artist_mnemonic)
        
        # Create buyer account
        self.buyer_address, buyer_mnemonic = self.buyer.create_buyer_account()
        self.buyer_private_key = mnemonic.to_private_key(buyer_mnemonic)
        
        logger.info(f"Artist Address: {self.artist_address}")
        logger.info(f"Buyer Address: {self.buyer_address}")
        
        return {
            "artist_address": self.artist_address,
            "artist_mnemonic": artist_mnemonic,
            "buyer_address": self.buyer_address,
            "buyer_mnemonic": buyer_mnemonic
        }
    
    def mint_ticket(self) -> int:
        """Mint a ticket NFT"""
        logger.info("=== Minting ticket NFT ===")
        
        event_name = "Concert-2025"
        ticket_name = "VIP-Front-Row"
        metadata_url = "ipfs://QmDemoMetadataHash"
        
        self.asset_id = self.minter.mint_ticket_nft(
            artist_address=self.artist_address,
            artist_private_key=self.artist_private_key,
            event_name=event_name,
            ticket_name=ticket_name,
            metadata_url=metadata_url
        )
        
        logger.info(f"Ticket NFT minted with Asset ID: {self.asset_id}")
        return self.asset_id
    
    def deploy_contract(self) -> tuple[int, str]:
        """Deploy the smart contract"""
        logger.info("=== Deploying smart contract ===")
        
        # This would typically use algokit project deploy
        # For demo purposes, we'll simulate the deployment
        # In a real implementation, you would use:
        # algokit project deploy localnet
        
        # Simulated values (replace with actual deployment)
        self.app_id = 123  # Would be returned from deployment
        self.contract_address = "YOUR_CONTRACT_ADDRESS"  # Would be returned from deployment
        
        logger.info(f"Contract deployed with App ID: {self.app_id}")
        logger.info(f"Contract Address: {self.contract_address}")
        
        return self.app_id, self.contract_address
    
    def list_ticket(self, price_micro_algo: int) -> str:
        """List ticket for sale in the contract"""
        logger.info("=== Listing ticket for sale ===")
        
        # This would typically be done through the contract client
        # For demo purposes, we'll simulate the listing
        
        logger.info(f"Ticket {self.asset_id} listed for {price_micro_algo} microALGOs")
        logger.info(f"Price: {price_micro_algo / 1000000} ALGO")
        
        return "listing_tx_id"
    
    def purchase_ticket(self, price_micro_algo: int) -> str:
        """Purchase ticket atomically"""
        logger.info("=== Purchasing ticket atomically ===")
        
        # Opt buyer into the asset
        self.buyer.opt_into_asset(
            buyer_address=self.buyer_address,
            buyer_private_key=self.buyer_private_key,
            asset_id=self.asset_id
        )
        
        # Purchase ticket atomically
        tx_id = self.buyer.buy_ticket_atomically(
            buyer_address=self.buyer_address,
            buyer_private_key=self.buyer_private_key,
            contract_address=self.contract_address,
            app_id=self.app_id,
            asset_id=self.asset_id,
            payment_amount=price_micro_algo
        )
        
        logger.info(f"Ticket purchased atomically!")
        logger.info(f"Transaction ID: {tx_id}")
        
        return tx_id
    
    def verify_ownership(self) -> bool:
        """Verify final ownership"""
        logger.info("=== Verifying ownership ===")
        
        # Check that buyer owns the asset
        buyer_owns = self.buyer.verify_asset_ownership(self.buyer_address, self.asset_id)
        
        # Check that artist no longer owns the asset
        artist_owns = self.buyer.verify_asset_ownership(self.artist_address, self.asset_id)
        
        logger.info(f"Buyer owns ticket: {buyer_owns}")
        logger.info(f"Artist owns ticket: {artist_owns}")
        
        return buyer_owns and not artist_owns
    
    def run_complete_demo(self) -> Dict[str, Any]:
        """Run the complete demo flow"""
        logger.info("🎫 Starting NFT Ticketing dApp Demo")
        logger.info("=" * 50)
        
        try:
            # Step 1: Setup accounts
            accounts = self.setup_accounts()
            
            # Step 2: Mint ticket NFT
            asset_id = self.mint_ticket()
            
            # Step 3: Deploy contract
            app_id, contract_address = self.deploy_contract()
            
            # Step 4: List ticket for sale
            price_micro_algo = 1000000  # 1 ALGO
            listing_tx = self.list_ticket(price_micro_algo)
            
            # Step 5: Purchase ticket atomically
            purchase_tx = self.purchase_ticket(price_micro_algo)
            
            # Step 6: Verify ownership transfer
            ownership_verified = self.verify_ownership()
            
            # Generate explorer links
            asset_explorer = f"https://testnet.algoexplorer.io/asset/{asset_id}"
            purchase_explorer = f"https://testnet.algoexplorer.io/tx/{purchase_tx}"
            
            result = {
                "success": ownership_verified,
                "artist_address": self.artist_address,
                "buyer_address": self.buyer_address,
                "asset_id": asset_id,
                "app_id": app_id,
                "contract_address": contract_address,
                "price_algo": price_micro_algo / 1000000,
                "purchase_transaction": purchase_tx,
                "ownership_verified": ownership_verified,
                "asset_explorer_url": asset_explorer,
                "purchase_explorer_url": purchase_explorer,
                "accounts": accounts
            }
            
            logger.info("=" * 50)
            if ownership_verified:
                logger.info("✅ Demo completed successfully!")
                logger.info("🎉 Ticket ownership transferred atomically!")
            else:
                logger.error("❌ Demo failed - ownership not verified")
            
            return result
            
        except Exception as e:
            logger.error(f"Demo failed with error: {e}")
            return {"success": False, "error": str(e)}


def main():
    """Main function to run the complete demo"""
    demo = TicketMarketplaceDemo()
    result = demo.run_complete_demo()
    
    print("\n" + "=" * 60)
    print("NFT TICKETING dAPP DEMO RESULTS")
    print("=" * 60)
    
    if result.get("success"):
        print("✅ SUCCESS: Complete atomic ticket transfer!")
        print(f"🎫 Asset ID: {result['asset_id']}")
        print(f"👨‍🎨 Artist: {result['artist_address']}")
        print(f"👤 Buyer: {result['buyer_address']}")
        print(f"💰 Price: {result['price_algo']} ALGO")
        print(f"🔗 Asset Explorer: {result['asset_explorer_url']}")
        print(f"🔗 Purchase Explorer: {result['purchase_explorer_url']}")
    else:
        print("❌ FAILED: Demo did not complete successfully")
        if "error" in result:
            print(f"Error: {result['error']}")
    
    return result


if __name__ == "__main__":
    main()
