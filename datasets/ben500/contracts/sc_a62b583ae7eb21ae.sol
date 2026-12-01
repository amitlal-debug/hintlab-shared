 
pragma solidity 0.8.3;

contract SimpleAuction {
    address public highestBidder;
    uint256 public highestBid;
    address public auctioneer;

    constructor(address _auctioneer) {
        require(_auctioneer != address(0), "Invalid auctioneer address");
        auctioneer = _auctioneer;
    }

    function bid() external payable {
        require(msg.value > highestBid, "Bid is too low");
        if (highestBid > 0) {
            payable(highestBidder).transfer(highestBid);
        }
        highestBidder = msg.sender;
        highestBid = msg.value;
    }

    function finalizeAuction() external {
        require(msg.sender == auctioneer, "Only auctioneer can finalize");
        payable(auctioneer).transfer(highestBid);
    }
}