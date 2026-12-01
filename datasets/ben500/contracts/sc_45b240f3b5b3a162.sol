 
pragma solidity ^0.8.0;

contract DividendPool {
    mapping(address => uint256) public userShares;
    uint256 public totalShares;
    uint256 public totalDividends;
    mapping(address => uint256) public claimedDividends;

    function depositShares(uint256 amount) external {
        userShares[msg.sender] += amount;
        totalShares += amount;
    }

    function distributeDividends(uint256 amount) external {
        totalDividends += amount;
    }

    function claimDividends() external {
        uint256 userDividend = (userShares[msg.sender] * totalDividends) / totalShares;
        require(userDividend > claimedDividends[msg.sender], "No dividends available");
        uint256 claimable = userDividend - claimedDividends[msg.sender];
        claimedDividends[msg.sender] += claimable;
    }
}