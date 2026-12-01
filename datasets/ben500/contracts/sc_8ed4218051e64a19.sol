contract ActionAuctionPlat {
    struct Auction {
        uint64 tokenId;
        uint64 startTime;   
        uint64 sellTime;    
    }
    Auction[] public auctions;   
    mapping(uint256 => uint256) public lastActionIndex;   
    uint64 public auctionDuration = 172800;   

    function isOnSale(uint256 _tokenId) external view returns(bool) {
        uint256 currentIndex = lastActionIndex[_tokenId];
        if (currentIndex > 0) {
            Auction storage currentAuction = auctions[currentIndex];
            uint64 nowTime = uint64(block.timestamp);   
            if ((currentAuction.startTime + auctionDuration > nowTime) && currentAuction.sellTime == 0) {
                return true;
            }
        }
        return false;
    }
}