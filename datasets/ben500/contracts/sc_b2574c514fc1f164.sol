contract Omnipurse {
  struct Donation {
    address donor;
    uint amount;
    bool isRefunded;
    uint256 time;
  }
  struct Purse {
    uint8 state;
    uint donationCount;
    mapping (uint => Donation) donations;
  }
  mapping (uint => Purse) public purseRegistry;

  function contributeToPurse(uint purseId) payable {
    Purse storage currentPurse = purseRegistry[purseId];
    if (currentPurse.state != 1) { throw; }
    currentPurse.donations[currentPurse.donationCount++] = Donation(msg.sender, msg.value, false, block.timestamp);
    return;
  }
}