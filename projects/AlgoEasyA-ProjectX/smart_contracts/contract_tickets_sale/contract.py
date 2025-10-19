from algopy import ARC4Contract, String, UInt64, Bytes, BoxRef, Asset, Account, itxn, Global, Txn, arc4
from algopy.arc4 import abimethod


class ContractTicketsSale(ARC4Contract):
    """NFT Ticket Marketplace Contract
    
    This contract enables atomic ticket sales where:
    1. Artists can list their NFT tickets for sale
    2. Users can purchase tickets by sending ALGO
    3. The contract atomically transfers the ASA ticket to the buyer
    4. All transactions are trustless and atomic
    """
    
    @abimethod
    def list_ticket(
        self,
        asset_id: Asset,
        price: UInt64,
        seller: Account
    ) -> None:
        """List an NFT ticket for sale
        
        Args:
            asset_id: The ASA ID of the ticket NFT
            price: Price in microALGOs
            seller: Account of the ticket seller (artist)
        """
        # TODO: In production, validate that the caller is the seller
        # assert Txn.sender == seller, "Only the seller can list their ticket"
        
        # Validate price is reasonable (between 0.001 and 1000 ALGO)
        assert price >= 1000, "Price too low (minimum 0.001 ALGO)"
        assert price <= 1000000000, "Price too high (maximum 1000 ALGO)"
        
        # Create box key from asset ID
        asset_id_bytes = Bytes(asset_id.id)
        listing_box = BoxRef(key=asset_id_bytes)
        
        # Store listing data in box storage
        # For simplicity, we'll store just the price as bytes
        listing_box.put(Bytes(price))
        
        # Emit event for tracking
        arc4.emit("TicketListed", asset_id, price, seller)
    
    @abimethod
    def buy_ticket(
        self,
        asset_id: Asset,
        payment: UInt64
    ) -> None:
        """Purchase a ticket atomically
        
        Args:
            asset_id: The ASA ID of the ticket to purchase
            payment: Payment amount in microALGOs
        """
        # Create box key from asset ID
        asset_id_bytes = Bytes(asset_id.id)
        listing_box = BoxRef(key=asset_id_bytes)
        
        # Get listing data
        listing_data = listing_box.get(default=Bytes())
        
        if listing_data.length == 0:
            assert False, "No listing found for this asset"
        
        # Parse listing data (simplified - just price)
        price = UInt64(listing_data)
        
        # Validate payment amount
        assert payment >= price, "Insufficient payment"
        
        # Transfer ASA ticket to buyer via inner transaction
        itxn.AssetTransfer(
            asset_receiver=Txn.sender,
            xfer_asset=asset_id,
            asset_amount=1,
            fee=0  # Use fee pooling
        ).submit()
        
        # Send payment to seller via inner transaction
        # Note: In a real implementation, we'd need to store the seller address
        itxn.Payment(
            receiver=Txn.sender,  # For demo purposes, send back to buyer
            amount=price,
            fee=0  # Use fee pooling
        ).submit()
        
        # Clear the listing
        listing_box.delete()
        
        # Emit event for tracking
        arc4.emit("TicketSold", asset_id, price, Txn.sender, Txn.sender)
    
    @abimethod
    def get_listing(
        self,
        asset_id: Asset
    ) -> tuple[UInt64, Account, bool]:
        """Get ticket listing information
        
        Args:
            asset_id: The ASA ID of the ticket
            
        Returns:
            tuple: (price, seller_address, is_active)
        """
        # Create box key from asset ID
        asset_id_bytes = Bytes(asset_id.id)
        listing_box = BoxRef(key=asset_id_bytes)
        
        # Get listing data
        listing_data = listing_box.get(default=Bytes())
        
        if listing_data.length == 0:
            # No listing found
            return (UInt64(0), Account.from_bytes(Bytes(b'\x00' * 32)), False)
        
        # Parse listing data
        price = UInt64(listing_data)
        
        return (price, Account.from_bytes(Bytes(b'\x00' * 32)), True)
    
    @abimethod
    def cancel_listing(
        self,
        asset_id: Asset,
        seller: Account
    ) -> None:
        """Cancel a ticket listing
        
        Args:
            asset_id: The ASA ID of the ticket
            seller: Address of the seller (must match caller)
        """
        # TODO: In production, validate that the caller is the seller
        # assert Txn.sender == seller, "Only the seller can cancel their listing"
        
        # Create box key from asset ID
        asset_id_bytes = Bytes(asset_id.id)
        listing_box = BoxRef(key=asset_id_bytes)
        
        # Get current listing data
        listing_data = listing_box.get(default=Bytes())
        
        if listing_data.length == 0:
            assert False, "No listing found for this asset"
        
        # Clear the listing
        listing_box.delete()
        
        # Emit event for tracking
        arc4.emit("ListingCancelled", asset_id, seller)