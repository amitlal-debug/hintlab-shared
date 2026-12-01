contract Tokenlock {
    uint256 public lockDuration;   
    uint256 public unlockTimestamp;   

    function initiateLock() external returns (uint256) {
        uint currentTime = block.timestamp;
        unlockTimestamp = currentTime + lockDuration;
        return unlockTimestamp;
    }
}