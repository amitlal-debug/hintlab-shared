 
pragma solidity ^0.8.0;

contract Auction {
    address public highestBidder;
    uint256 public highestBid;

    function placeBid(uint256 amount) external {
        require(amount > highestBid, "Bid amount too low");
        highestBidder = msg.sender;
        highestBid = amount;
    }

    function getHighestBid() external view returns (uint256) {
        return highestBid;
    }
}