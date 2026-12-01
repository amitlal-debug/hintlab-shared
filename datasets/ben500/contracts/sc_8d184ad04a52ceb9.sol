 
pragma solidity ^0.8.0;

contract DonationTracker {
    mapping(address => uint256) public donations;
    uint256 public totalDonations;

    function donate() external payable {
        donations[msg.sender] += msg.value;
        totalDonations += msg.value;
    }

    function withdrawDonation(uint256 amount) external {
        require(donations[msg.sender] >= amount, "Insufficient donation");
        donations[msg.sender] -= amount;
        payable(msg.sender).transfer(amount);
    }
}