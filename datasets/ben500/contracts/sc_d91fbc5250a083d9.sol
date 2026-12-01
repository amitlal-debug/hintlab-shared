 

pragma solidity ^0.8.0;

contract BorrowLimitController {
  uint public minBorrowLimit;
  uint public maxBorrowLimit;

  constructor(uint _minBorrowLimit, uint _maxBorrowLimit) {
    minBorrowLimit = _minBorrowLimit;
    maxBorrowLimit = _maxBorrowLimit;
  }
}