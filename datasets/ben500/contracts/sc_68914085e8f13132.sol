 
pragma solidity ^0.8.0;

contract ProfitSharing {
    mapping(address => uint256) public shares;
    uint256 public totalShares;

    function addShare(address user, uint256 share) external {
        shares[user] += share;
        totalShares += share;
    }

    function removeShare(address user, uint256 share) external {
        require(shares[user] >= share, "Insufficient shares");
        shares[user] -= share;
        totalShares -= share;
    }

    function distributeEarnings(uint256 profitPool) external {
        require(totalShares > 0, "No shares available");
        uint256 profitPerShare = profitPool / totalShares;
        for (address user : users) {
            shares[user] += profitPerShare * shares[user];
        }
    }
}