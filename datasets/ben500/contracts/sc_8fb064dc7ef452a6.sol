 
pragma solidity ^0.8.0;

contract FeeCollector {
    mapping(address => uint256) public fees;
    uint256 public totalFees;

    function collectFee(address user, uint256 amount) external {
        fees[user] += amount;
        totalFees += amount;
    }

    function withdrawFee() external {
        uint256 userFee = fees[msg.sender];
        require(userFee > 0, "No fees to withdraw");
        fees[msg.sender] = 0;
        payable(msg.sender).transfer(userFee);
    }
}