contract DVPlock {
    uint256 public unlockTimestamp;   

     
    function release() public returns (bool) {
        require(block.timestamp >= unlockTimestamp, "Funds are still locked");
        return true;
    }
}