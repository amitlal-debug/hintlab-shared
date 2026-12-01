 
pragma solidity ^0.8.18;

contract YieldDistributor {
    uint256 public totalYield;

    function distributeYield(uint256 amount, uint256 totalShares) public {
        require(totalShares > 0, "No shares available");
        uint256 yieldPerShare = totalYield / totalShares;
        totalYield -= yieldPerShare * totalShares;  
    }
}