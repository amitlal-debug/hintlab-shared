contract TokenLock {
    mapping (address => bool) isOwner;
    mapping (address => uint256) public lockedAmounts;
    mapping (address => uint256) public unlockTimestamps;

     
    function release(address _user) external returns (bool) {
        require(block.timestamp >= unlockTimestamps[_user], "Tokens are still locked");
        lockedAmounts[_user] = 0;
        unlockTimestamps[_user] = 0;
        return true;
    }
}