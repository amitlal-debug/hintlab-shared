 
pragma solidity ^0.8.0;

contract DividendPayout {
    mapping(address => uint256) public shares;
    uint256 public totalShares;

    function addShares(address user, uint256 amount) external {
        shares[user] += amount;
        totalShares += amount;
    }

    function removeShares(address user, uint256 amount) external {
        require(shares[user] >= amount, "Insufficient shares");
        shares[user] -= amount;
        totalShares -= amount;
    }

    function distributeDividends(uint256 dividendPool) external {
        require(totalShares > 0, "No shares available");
        uint256 dividendPerShare = dividendPool / totalShares;
        for (address user : users) {
            shares[user] += dividendPerShare * shares[user];
        }
    }
}