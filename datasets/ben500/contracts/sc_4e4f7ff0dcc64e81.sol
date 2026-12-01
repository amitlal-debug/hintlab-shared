 
pragma solidity ^0.8.0;

contract FeeCollector {
    mapping(address => uint256) public fees;
    uint256 public totalFees;

    function collectFee(uint256 amount) external {
        fees[msg.sender] += amount;
        totalFees += amount;
    }

    function refundFee(uint256 amount) external {
        require(fees[msg.sender] >= amount, "Insufficient fee balance");
        fees[msg.sender] -= amount;
         
    }
}