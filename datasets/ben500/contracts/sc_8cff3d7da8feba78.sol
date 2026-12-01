contract LockedTokenVault {
     
    uint256 public releaseStartTimestamp;

     
    function isReleaseStart() external view returns (bool) {
        return block.timestamp >= releaseStartTimestamp;
    }
}