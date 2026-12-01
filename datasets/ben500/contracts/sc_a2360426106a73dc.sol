 
pragma solidity ^0.8.0;

contract DividendDistributor {
    mapping(address => uint256) public shares;
    mapping(address => uint256) public claimedDividends;
    uint256 public totalShares;
    uint256 public totalDividends;

    function depositShares(uint256 amount) external {
        shares[msg.sender] += amount;
        totalShares += amount;
    }

    function distributeDividends(uint256 amount) external {
        totalDividends += amount;
    }

    function claimDividends() external {
        uint256 userShare = (shares[msg.sender] * totalDividends) / totalShares;
        require(userShare > claimedDividends[msg.sender], "No dividends available");
        uint256 claimable = userShare - claimedDividends[msg.sender];
        claimedDividends[msg.sender] += claimable;
    }
}